# 802.11 原始帧发送与离线构造

SDK v2.4.0 / 固件 v1.10.33，ESP32-S2、MicroPython v1.29.0、ESP-IDF v5.5.2。
`espctrl.esp_wifi_80211_tx()` 原生封装与 `wifi_frames` 纯Python帧构造器。
espctrl API_VERSION为2。使用前检查
`espctrl.capabilities().get('wifi_raw_tx', False)` 或函数是否存在。
支持用户提供完整原始缓冲区；没有额外帧子类型白名单、自动重试、后台循环或包装层速率限制。
**实际可发送的帧仍由原版ESP-IDF驱动决定，不承诺任意类型或无限吞吐。**

## 原生发送接口

```python
espctrl.esp_wifi_80211_tx(ifx, frame, en_sys_seq=True)  # 成功返回None
```

| 参数 / 常量 | 合同 |
| --- | --- |
| ifx | 整数0或1；`espctrl.WIFI_IF_STA=0`，`WIFI_IF_AP=1`；不接受bool |
| frame | 24～1500字节的二进制buffer，支持bytes、bytearray和memoryview；不接受str |
| en_sys_seq | bool，默认True使用驱动序列号；False保留帧中的序列控制字段 |
| RAW_FRAME_MAX | 1500，来自当前SDK原始发送API上限 |

不单独传len，使用实际buffer字节数，避免长度与缓冲区不符。
每次调用仅提交一帧，返回None表示驱动接受请求，不表示已经发射成功或对端接收/ACK。
没有注册TX完成回调，不接管其他模块的回调。
包装层复制到独立可写bytearray后在同一GIL区间提交，保持输入对象不变；每次最多额外复制1500字节，
不保存帧、创建任务或增加全局发送队列。GC回收临时副本，不需要close。

要求现有本机解锁、未进入下载流程；否则OSError(13)。参数错误在发送前抛TypeError/ValueError，
整数转换溢出可抛OverflowError，内存分配失败抛MemoryError；IDF错误原样抛 `OSError(esp_err_t)`，不重试、不吞错。
无需为了raw TX添加磁盘导出/Busy状态限制；这些状态也不自动初始化或停止射频。

## 驱动边界与射频所有权

原版IDF公开支持 **Beacon、Probe Request、Probe Response、Action和非QoS Data**；
不支持该API发送加密或QoS帧。帧长度、接口、连接后的序列号和部分地址/标志组合也由驱动校验。
自定义缓冲区按原样提交，即使其子类型最终不受驱动支持；此时以驱动错误为准。
本实现没有修改闭源Wi-Fi库、校验函数、信道/功率约束或驱动内部发送策略。
依据：[ESP-IDF原始发送API](https://docs.espressif.com/projects/esp-idf/en/v5.5.2/esp32s2/api-reference/network/esp_wifi.html#_CPPv417esp_wifi_80211_tx16wifi_interface_tPKvib)、
[Packet Send使用条件](https://docs.espressif.com/projects/esp-idf/en/v5.5.2/esp32s2/api-guides/wifi.html#wi-fi-80211-packet-send)。

调用者先通过现有 `network.WLAN` 显式开启相应STA/AP接口，或自行建立满足IDF要求的运行环境。
发送函数不启停Wi-Fi、不扫描、不改模式或信道，不额外打开混杂模式；CSI配置保持不变。
STA/AP共用一个物理射频，帧内的DS信道IE只是声明，不会把实际发射切到该信道。
已有连接时保留默认 `en_sys_seq=True`，False可能由驱动拒绝。
反复发送由调用者控制检查点、期限及让出调度；驱动可能返回队列/内存错误，包装层不会无限等待或重发。
使用`apphw.hw_true_random()`时仍须满足其RF互斥条件。

## 帧构造器

```python
import wifi_frames
```

仅处理字节，不导入network/espctrl，不触发射频。固件将SDK的 `lib/wifi_frames.py` 冻结为模块；
电脑端离线测试可把lib加入Python路径；设备端使用固件内置的wifi_frames模块。原生发送要求固件启用espctrl。

所有MAC参数为6字节bytes-like，SSID可为str（UTF-8）或bytes-like，最多32字节。
构造器返回新的bytearray，**不含Radiotap或FCS**；不自动填写真实接口MAC、实时时戳、加密或协议对话状态。
序列号seq为0～4095，duration为0～65535，timestamp为0～2^64−1。
用户可修改结果或直接传自己的缓冲区，不需要使用构造器才能发送。

| 函数 | 帧格式与主要参数 |
| --- | --- |
| `beacon(source, *, bssid=None, ssid=b'PWKS2-Lab', channel=1, interval=100, capability=1, timestamp=0, seq=0, duration=0, rates=DEFAULT_RATES, ies=b'')` | 广播目的地址；timestamp/interval/capability固定字段；SSID、rates、DS信道IE及自定义尾部；bssid默认source |
| `probe_request(source, *, ssid=b'', destination=BROADCAST, bssid=BROADCAST, seq=0, duration=0, rates=DEFAULT_RATES, ies=b'')` | 通配或定向Probe Request；不包含Beacon固定字段 |
| `probe_response(source, destination, *, bssid=None, ssid=b'PWKS2-Lab', channel=1, interval=100, capability=1, timestamp=0, seq=0, duration=0, rates=DEFAULT_RATES, ies=b'')` | 显式目的地址，固定字段/IE同Beacon；不自动接收Probe Request并响应 |
| `action(source, destination, bssid, category, payload=b'', *, seq=0, duration=0)` | 24字节头后为category一字节和自定义body；按类别所需的action code/OUI等由调用者提供 |
| `data(addr1, addr2, addr3, payload=b'', *, to_ds=False, from_ds=False, addr4=None, seq=0, fragment=0, duration=0)` | 非QoS Data，原始payload，不自动添加LLC/SNAP；双方DS均True时要求addr4；fragment为0～15 |
| `ie(element_id, value)` | IE编号0～255、内容0～255字节，返回bytes |

channel为1～14的帧内声明，interval单位TU（1024μs）；capability为16位位图。
rates为1～8个已编码速率字节，默认 `82 84 8b 96`（basic 1/2/5.5/11Mbps），第9个及以后速率可自行用扩展IE表示。
ies为保持原样的附加字节，允许重复/非标准/截断IE用于解析器实验；构造器不保证这些内容符合完整IEEE规范。
完整构造结果仍不得超过1500字节；越界或类型不符会在返回前报错。
四地址Data构造仅保证24/30字节头布局，不保证驱动支持该DS组合；本版没有QoS、加密或控制帧构造器。

## 实验示例

[wifi_frame_lab.py](../examples/wifi_frame_lab.py)生成五种虚构帧并显示长度，运行时不启RF、不发送。
下面是单帧发送的显式调用示例，使用本机接口MAC：

```python
import network
import espctrl
import wifi_frames

sta = network.WLAN(network.STA_IF)
started_here = not sta.active()
if started_here:
    sta.active(True)
try:
    frame = wifi_frames.probe_request(sta.config('mac'), ssid=b'PWKS2-Lab')
    espctrl.esp_wifi_80211_tx(espctrl.WIFI_IF_STA, frame)
finally:
    if started_here:
        sta.active(False)
```

示例显式创建WLAN可能初始化Wi-Fi；active(False)恢复接口启用状态，不承诺回收全部驱动初始化内存。
已有连接/信道不会由发送函数自动切换。Beacon生成和发射不等于建立可关联的AP，
Probe/Action/Data原始发送也不提供完整接收、协议状态机或连接服务。

## 验证边界

主机检查覆盖独立Golden字节向量、帧控制/地址/小端序/固定字段/IE、DS/fragment、UTF-8字节数和长度边界。
真实MicroPython测试编译生产封装，通过模拟IDF发送端验证权限、参数、bytes/bytearray/memoryview副本、
完整原始字节及驱动错误返回、单次提交与500次循环；模拟发送不会产生RF。
目标固件编译不替代空口验收，实际发射、抓包、信道、接收端解析和驱动对不同帧的接受情况仍待实机验证。
