# 固件 API 与硬件契约

SDK v2.4.0；审查基线：PWKS2 v1.10.33 / ESP32-S2 / MicroPython v1.29.0，2026-10-30。
本文是独立应用项目的接口依据，交互接口单独见 [appui](APPUI.md)，无需查阅 C 源码。
固件版本在 System → Device → Firmware 查看；能力有差异时使用 `hasattr` 做启动前检查。
版本相同不能替代硬件验收；不同硬件或自行修改固件时须重新核对本契约。

当前可选扩展 [espctrl API 2](ESPCTRL.md) 提供 PWKS2 固件元数据、板级资源保留状态和能力查询，
通用诊断直接使用 MicroPython 已有接口。显式使用射频的
[原始 802.11 单帧发送与离线帧构造](WIFI_RAW_TX.md) 单独定义参数、错误和原版 IDF 驱动边界。
资源使用条件见[运行环境](COMPATIBILITY.md)。

板载输出接口见下文[白光LED](#白光-led)与[红外LED](#红外-led)：GPIO17通过apphw调光，
GPIO16通过MicroPython的esp32.RMT发射载波脉冲。两项已按当前固件v1.10.38再次核对，
不要求获取主固件或独立电器应用源码即可依据本文编写程序。

锁屏表盘使用独立[Clockface API 1](CLOCKFACE.md)及64KiB内部数据分区，通过网页安装；不是TF Playground入口。

## 执行与依赖

固件挂载 TF 卡为 `/sd`，从 `/sd/playground` 逐级浏览 `.py` 文件。
launcher 读取整个源文件，两条执行路径共用以下入口命名空间：

```python
namespace = {"__name__": "__main__", "__file__": selected_full_path}
exec(source, namespace, namespace)
```

| 类型 | 执行与异常 | 服务影响 |
| --- | --- | --- |
| 普通脚本 | worker 同步 exec；捕获 Exception，不能保证 SystemExit/KeyboardInterrupt 后服务继续 | 占用 worker，延迟后续命令和 HID 恢复 |
| 首行 `# pwks2: appui` | 独立 16 KiB 栈线程；捕获 BaseException 并 finally 收尾 | worker 继续轮询；FIDO2 暂停，程序结束且 GUI 解绑后恢复 |

必须显式调用 `main()`；返回值不会成为系统成功状态。被运行器捕获的异常显示 `PY ERR`，
正常返回显示 `Done`，普通任务提交结果时进入只读结果页。文件菜单每层最多 24 项，
子目录不显示 `../`，F1 返回上一级；每层最多显示 24 个实际项目。隐藏项不显示，普通文件只列 `.py`（扩展名不区分大小写）。

每次入口有新全局字典，但不是新进程；导入模块会缓存，硬件不会自动释放。
不改变当前工作目录、不自动加入同目录 import 路径、不提供命令行参数或硬超时。
worker 栈为 16 KiB，源文件及数据使用 Python 堆；大文件应分块读取。
交互线程仍共享 VM/GIL，原生阻塞可能拖住 worker；两条路径都没有强制终止能力。
应及时让出调度，不创建超出主程序生命周期的线程。

设备内置 `apphw`、`busy`、`usb_keyboard_runtime`，以及 MicroPython 标准
`time`、`os`、`json`、`hashlib`、`machine`、`esp32`、`network` 等模块。
不能假设所有 CPython 标准库或 pip 包存在。编辑器提示在 `api/*.pyi`，只供开发使用。

## GC 与退出回收

两条Playground运行路径共享内部GC管理。
执行应用前保存 gc.isenabled() 与 gc.threshold()，在正常返回或异常展开时恢复；
包括应用主动关闭自动 GC、改变阈值，以及抛出 MemoryError、SystemExit、KeyboardInterrupt 的情况。
原本关闭的自动 GC 不会被强制开启；恢复的是进入时的策略，不是固定阈值。
异常捕获范围：普通脚本的 SystemExit/KeyboardInterrupt 仍可能终止 worker，
其 finally 会恢复策略并尝试回收，不能把回收当作运行器重启或强制取消能力。

应用只请求回收，不在其 exec 执行帧内强制 collect。普通任务在命令分发与 Busy 上下文退出后回收；
交互任务在所有者执行结束、GUI 解绑并回收会话后，由服务轮询处理请求。
重复请求合并，不按帧或每次 API 调用触发 GC；回收由服务线程处理。
回收抛出普通异常时保留请求，记录错误并在后续服务轮询重试，不终止 worker。
交互线程的启动参数采用可清空容器，避免线程参数根在退出期间继续保留整份入口源码。
回收过程若由终结器改变 GC 策略，返回时也恢复回收前设置。

不清空应用的 globals 或 sys.modules：被其他对象引用的回调/函数仍可工作，也仍会占用内存。
循环引用在不可达后可回收，保守栈扫描可能延迟释放部分对象；不承诺退出后立即回到精确的启动内存值。
已缓存模块、用户遗留线程/回调及驱动资源不会因此自动卸载或释放，外设仍须 finally/deinit。
无限循环、永不返回的原生调用无法到达恢复与回收检查点；GC 停顿和碎片也没有实时保证。
这是共享 VM 中的生命周期管理，不构成对修改共享模块/内部函数的脚本的隔离机制。

## apphw

```python
import apphw
```

| 调用 | 返回与边界 |
| --- | --- |
| `hw_security_unlocked()` | `bool`，当前本机是否解锁。副作用前和长任务工作单元之间检查 |
| `hw_usb_download_active()` | `bool`，为真时拒绝新操作并及时结束 |
| `hw_usb_sd_state()` | `0` 本地、`1` 导出给电脑、`2` 主机弹出待回收；只有 `0` 可访问 SD |
| `hw_status_set(4, text)` | 更新 Playground 状态，返回 `None`；使用最多 15 字节英文，可能被 Running 遮挡或 Done/PY ERR 覆盖 |
| `hw_result_set(title, items, details=None)` | 提交结果副本，返回 `None`，容量与门禁见下节 |
| `hw_result_clear()` | 清除待显示结果，返回 `None`；不负责退出当前 GUI 页面 |
| `RESULT_MAX_ITEMS` | `64` |
| `hw_button_state(index)` | F1/F2/F3 消抖状态 `bool`，索引 `1..3`，非法值抛 `ValueError` |
| `hw_encoder_position()` | 编码器累计位置整数，非独占 UI 事件；菜单另有方向映射 |
| `hw_encoder_pressed()` | 编码器消抖按下状态 `bool` |
| `hw_oled_ready()` | 驱动就绪 `bool`，不授予画屏权限 |
| `hw_white_led_set(percent)` | 设置 GPIO17 白光 LED，位置参数整数 `0..100`，精度 1%；0 熄灭并释放 PWM，100 最大标称占空比；成功返回 None，要求解锁且未下载 |
| `hw_white_led_get()` | 返回最近成功应用的亮度整数 `0..100`；这是驱动状态，不是光照/电流传感读数，不要求解锁 |
| `hw_battery_voltage()` | 电池电压 `float`，读不到时为 `None` |
| `hw_charging()` | 充电状态 `bool` |
| `hw_timezone_minutes()` | 用户保存的显示时区偏移分钟数，默认 `540`（UTC+9） |
| `hw_rtc_set((year, month, day, hour, minute, second))` | 六项 UTC 时间，年份 `2000..2099`，有效日历值；写 RTC 并更新系统 UTC，成功返回 `None`；要求已解锁且未进入下载流程 |
| `hw_keyboard_layout()` | 保存的HID布局索引0～4；含义见下文 |
| `hw_auto_lock()` | 保存的锁屏选项0～5；含义见下文 |
| `hw_true_random(count)` | 返回1～256字节的bytearray，硬件熵源和失败条件见下节 |

以上函数可因类型、参数、设备状态或硬件故障抛出异常，不应吞掉异常后显示成功。
`hw_button_state` 是状态采样，必须自行实现先释放再按下、期限和停止检查点。
普通任务的 Busy 屏蔽菜单事件，不提供通用脚本取消；不可在任务中无限等菜单。
交互程序使用 appui 独占事件，不能以 apphw 状态采样替代它。
有参数的公开 apphw 原生函数均按位置调用，例如 `hw_button_state(1)`；
`hw_button_state(index=1)`、`hw_result_set(title="X", items=[])` 不被支持。
类型定义中的 `/` 表示这一限制。本文只定义公开参数；内部系统调用的额外参数不属于应用契约。

## 硬件随机数

`apphw.hw_true_random(count, /) -> bytearray`，count为整数1～256。
要求解锁、未下载、USB存储为本地状态；参数越界抛ValueError，资源或硬件失败抛OSError。
使用前用`hasattr(apphw, "hw_true_random")`检查能力。

当前实现使用ESP32-S2的SAR硬件熵源：在原生互斥内暂停并恢复电池ADC，
临时启用熵源后调用 `esp_fill_random()`，完成后关闭自身启用的熵源。
Wi-Fi驱动未初始化或处于NULL模式时才允许；STA/AP/ESP-NOW正在使用无线资源时会失败，
不会擅自关闭无线连接。该接口不能同时保证其他程序不重配ADC/无线，应用须遵守硬件所有权约定。
不要用重复尝试、伪随机回退来掩盖硬件失败；需要安全随机数据时应停止并报告错误。

## 结果页

仅在已解锁、Busy 内且未进入下载模式时调用：

```python
apphw.hw_result_set("Example", ["Item 1"], ["Detail line 1\nDetail line 2"])
```

| 字段 | 约束 |
| --- | --- |
| `title` | `str`，可打印 ASCII，最多 15 字节 |
| `items` | list/tuple，最多 64 个 `str`，每项可打印 ASCII，最多 47 字节 |
| `details` | 省略、`None`，或与 items 等长的 list/tuple；每项 `str` 最多 95 字节，除换行外为可打印 ASCII，最多 4 行 |

空列表允许。空详情字符串表示该项没有详情页。长度和字符不符合会抛异常；
容量是编码字节数，不能直接提交中文或控制字符。提交会复制所有文本，后一次
提交替换前一次；不需要保留 Python 列表，不会立即显示或让 Python 等待用户。
全部 Busy 层结束后 GUI 消费一次结果。新外层 Busy、下载、VM 初始化和运行异常
会清除待显示结果；直接从 REPL 调用者须自行处理失败后的 `hw_result_clear()`。

旋转浏览列表，选中项居中；F3/滚轮按下打开详情，详情中 F1/F3/滚轮按下返回；
列表 F1 回原文件位置，F2 无动作。显示与输入由固件管理，任务无页面回调。
提示必须位于屏幕底部左/中/右，分别对应F3/F2/F1，只显示动作名、不显示按键编号。
自绘页面使用 [功能键提示显示](DEVELOPMENT.md#功能键提示显示) 中的坐标、字号和对齐方式。

## Busy 与键盘

System → Security → Auto lock 提供自动锁屏，默认5分钟。Playground 普通脚本执行期间、
交互 appui job 从启动到收尾期间暂停计时，结束后重新开始；仅浏览文件列表仍会计时。
`apphw.hw_auto_lock()` 返回保存的选项：0=关闭、1/2/3/4/5=1/2/5/10/30分钟；
使用`hasattr`检查能力。内部清理确认接口不属于应用 API。

`from busy import Busy`，用 `with Busy():` 保护有限操作。Playground 自带外层，
允许嵌套；模块会等待 GUI 首次刷新，最长 2000 ms，锁屏或等待超时抛异常，
退出时只释放本层。不要复制自己的 `busy.py` 到设备覆盖系统模块。
不提供修改弹窗正文、动态进度或强制结束外层 Busy 的公共应用接口。

`usb_keyboard_runtime.type_text(text) -> bool` 使用当前 USB 键盘，要求解锁、
未下载且键盘就绪，并对整串串行发送。使用 System → USB & Web → HID keyboard
选择的布局，默认 US；另有 JIS、UK、DE、FR Linux，电脑端需匹配。支持常用 ASCII，
不支持的字符会跳过（包括非 ASCII；`\r` 也跳过）。`True` 不代表目标应用
接受了每个预期字符；应用应先校验文本、限制长度，处理失败并停止，不能重发
可能已部分送达的文本。公共模块负责 key-up 与恢复，不访问其私有对象。

`apphw.hw_keyboard_layout() -> int`查询保存布局：
0=US、1=JIS、2=UK、3=DE、4=FR Linux。调用前用`hasattr`检查绑定是否存在。
布局选择不增加非 ASCII 输入能力，也不会切换电脑输入法；JIS 应使用英文/半角直接输入。

## 白光 LED

引脚为 **GPIO17，高电平有效**。公开接口：

```python
apphw.hw_white_led_set(30)         # 位置参数int 0..100 -> None，1%步进
apphw.hw_white_led_get()           # -> int 0..100
```

锁屏时仅系统手电控制；解锁交接时熄灭，此后可由用户脚本通过以上 API 控制，
无需打开 appui 或 Busy。写入前检查解锁/下载状态，失败抛 RuntimeError，
参数越界抛 ValueError，类型不符抛 TypeError，硬件失败抛 OSError。
使用前可检查 `hasattr(apphw, "hw_white_led_set")`，确认绑定可用。

```python
import apphw
import time


def main():
    if not apphw.hw_security_unlocked() or apphw.hw_usb_download_active():
        raise RuntimeError("Unlocked device required")
    try:
        apphw.hw_white_led_set(30)
        print("White LED:", apphw.hw_white_led_get(), "%")
        time.sleep_ms(500)
    finally:
        apphw.hw_white_led_set(0)


if __name__ == "__main__":
    main()
```

亮度只在 RAM，普通脚本返回或关闭 appui 不自动熄灯；短暂任务应在 finally 中关闭。
Playground 与网页管理互斥，Playground 运行期间不会锁屏；API 在应用入口线程使用，
沿用现有运行门禁，无需并发仲裁。锁屏系统手电与解锁后的用户控制分时使用同一驱动。
解锁期间普通界面不周期性改写脚本亮度；应用通过本API调整白光亮度。
重启/固件退出清理时熄灭，不保存亮度设置。UI 撤销不等于脚本返回，使用者仍需清理资源。

PWM 固定 5 kHz / 13-bit；LEDC 低速通道 7 和定时器 3 从 machine.PWM 分配器保留，
其他用户 PWM 可用 7 个通道、3 个频率定时器。GPIO17 只通过本 API 控制，
不要另建 Pin/PWM 或直接调用 LEDC，否则驱动读数和清理不能保证正确。

## 红外 LED

引脚为 **GPIO16，高电平有效，空闲/关闭为低电平0**。使用现有MicroPython v1.29.0的
`machine.Pin`与`esp32.RMT`，不依赖额外Python库或电器码库；apphw没有专用红外发送函数。
GPIO16用于板载红外驱动，不能当作外部14针接口的通用GPIO。白光GPIO17仍只使用上节apphw接口。

### 调用接口

| 调用 | 参数、返回与边界 |
| --- | --- |
| `Pin(16, Pin.OUT, value=0)` | 设置红外输出并保持初始关闭 |
| `RMT(pin=pin, resolution_hz=1_000_000, idle_level=0, tx_carrier=(frequency_hz, duty_percent, 1), num_symbols=64)` | 创建发送器；通道由驱动分配，使用关键字参数，不需要固定通道编号 |
| `tx.write_pulses(durations, levels)` | 两个等长、非空的list/tuple，按位置传入；返回None，提交发送后仍需等待完成 |
| `tx.wait_done(timeout=100)` | timeout单位为**毫秒**；完成返回True，超时返回False，其他驱动错误可抛OSError |
| `tx.deinit()` | 释放此RMT实例；在finally中调用 |
| `pin.init(Pin.OUT, value=0)` | RMT释放后恢复红外引脚关闭，不能只依靠GC |

`resolution_hz=1_000_000`时一tick为1微秒，因此durations就是每段持续的微秒数。
levels是对应的0/1逻辑电平；高有效接线下，1表示有载波的mark，0表示无载波的space。
每段使用1～32767 tick整数，较长间隔由应用拆成多个相同电平片段；不要依赖底层自动分段。
仅传durations时，`write_pulses(durations, 1)`表示从高电平开始交替，但显式levels更便于检查。

`tx_carrier`依次为载波频率Hz、占空比百分数、高有效标记。
38kHz/33%只是常用示例，实际频率、占空比、脉冲编码及重复间隔须按目标协议指定；
这里的占空比是红外载波占空比，不是白光亮度。`idle_level=0`保持发送结束时关闭。
`wait_done(timeout=0)`仅查询是否完成，不等待；实际发送使用正数毫秒期限，避免负数无限等待。
不要同时传resolution_hz和clock_div；构造/发送失败时报告错误，避免连续重建发送器重试。

### 可直接运行的短波形示例

这是有限的发射测试波形，**不对应电器按键**。从Playground运行一次即结束，不自动扫描或发送电源命令。

```python
import apphw
from machine import Pin
from esp32 import RMT


def main():
    if (not apphw.hw_security_unlocked()
            or apphw.hw_usb_download_active()
            or apphw.hw_usb_sd_state() != 0):
        raise RuntimeError("Unlocked local SD required")

    pin = Pin(16, Pin.OUT, value=0)
    tx = None
    try:
        tx = RMT(pin=pin, resolution_hz=1_000_000,
                 idle_level=0, num_symbols=64,
                 tx_carrier=(38_000, 33, 1))
        durations_us = (500, 500, 500, 500)
        levels = (1, 0, 1, 0)
        tx.write_pulses(durations_us, levels)
        if not tx.wait_done(timeout=100):
            raise RuntimeError("IR transmission timed out")
    finally:
        try:
            if tx is not None:
                tx.deinit()
        finally:
            pin.init(Pin.OUT, value=0)


if __name__ == "__main__":
    main()
```

RMT属于原生外设接口，不会自动调用apphw的解锁门禁或接管应用生命周期。
应用自行检查运行条件，发送有限波形，等上一帧完成后再调用write_pulses；
当前实现再次write_pulses时可能阻塞等待上一帧，不能以连续提交替代显式超时。
重复发送的程序应在每帧之间检查退出/运行条件并让出调度，不用无限loop或遗留后台线程。
同一GPIO16只能由当前发射程序持有，不能再创建PWM或并行使用另一RMT实例。
长程序的用户退出逻辑仍按[开发规范](DEVELOPMENT.md)或[appui](APPUI.md)处理。

完成等待仅说明驱动已发送，不能证明接收端识别、控制距离或协议兼容；这些需要实机验证。

## 文件与资源所有权

固件自动创建 `/sd/scripts`、`/sd/playground`、`/sd/playground_data`；
`/sd/playground_data/<app_id>` 及其文件由部署工具或应用创建。
使用绝对路径，嵌套入口的 `__file__` 是完整路径；无需更改工作目录。
USB SD/Key 导出时不能同时访问对应介质；电脑安全弹出且本地恢复后再运行。

当前只使用固定64MiB的 `/sd/.secure/key.img`，解锁后的虚拟挂载点为 `/sd/key`，
不要求普通TF卡有key占位目录。账号位于 `/sd/key/password`，OTP位于 `/sd/key/totp`，
FIDO数据位于 `/sd/key/fido`；这些不是普通应用的数据目录。
Playground使用可信代码模型；不访问凭据、不改挂载、USB配置、eFuse或系统PIN是开发约定，
不是路径隔离或权限沙箱。仅运行可信程序，不篡改共享模块；退出程序不会恢复模块修改或清理任意后台任务。
Wi-Fi 只释放自己启用的接口/连接；文件用上下文管理器，外设用 `finally` 清理。
需要由可信配置程序修改Wi-Fi信息时，遵循 [配置优先级和专用读写约定](WIFI_CONFIG.md)，
不要将这种用途扩展成读取账号或其他秘密。

`hw_command_get`、`hw_list_set`、USB attach/detach、Busy 底层计数、
安全卷和设备下载接口属于系统协调范围，不是应用SDK。页面、焦点和
独占输入使用 [appui](APPUI.md)；不要直接操作 OLED/LVGL 绕过固件。

## 硬件资源

本表对应 PWKS2 / LOLIN S2 Mini 接线；GPIO 数字是芯片编号，不是排针序号。
连接器 #14～#1 的完整针序、3.3V/5V 供电、ADC/DAC/触摸能力及总线示例见
[外部 14 针接口开发指南](EXTERNAL_HARDWARE.md)。其中 EX_IO1～5 虽有 ADC1 功能，
当前电池驱动已占用 ADC1，未开放应用共享采样接口，不能直接套用 machine.ADC 示例。

| 资源 | GPIO / 配置 | 应用规则 |
| --- | --- | --- |
| 红外 LED | 16，高电平有效，空闲0；RMT载波按协议设置 | 已解锁应用按红外LED小节使用Pin/RMT；不作为外部扩展GPIO使用，结束时deinit并恢复低电平 |
| 白光 LED | 17，高电平有效，5 kHz PWM | 锁屏由系统控制；解锁用 hw_white_led_set/get，不重配引脚 |
| OLED / RTC I2C | SCL 6、SDA 8，400 kHz；OLED 0x3C/0x3D，RTC 0x32 | 系统专用，不重新初始化 |
| OLED | 128×64 单色，33 ms 刷新检查 | 使用结果接口或 appui，不直接访问驱动 |
| TF SPI | CS 21、MOSI 18、SCK 34、MISO 33；开机首次解锁初始化时从40 MHz只读检测，失败降至20/10/5 MHz，实际由卡片协商；实机待验证 | 系统专用，不自行 mount 或配置 |
| 编码器 | A 9、B 7、按下 39 | appui 事件或 apphw 状态，不重配引脚 |
| 功能键 | F1 12（右下）、F2 13（中下）、F3 14（左下） | appui 事件或 apphw 消抖状态 |
| 电池 / 充电 | ADC 10、分压 1/2；充电 11，低有效 | 使用 apphw 电压/充电接口，不重配 |
| 外部 IO1..5 | 1、2、3、4、5 | 使用前核对外部电路和资源冲突 |
| 外部 SPI | SCK 36、MISO 35、MOSI 38 | 选 SPI(1)，显式引脚；TF 占用 SPI(2)；CS 另选空闲 IO |
| 外部 I2C | SCL 37、SDA 40，已上拉 | SoftI2C 或 I2C(1)；系统 I2C0 不重配；生命周期见外部指南 |
| 未使用引脚 | 15 | 仅当前板级定义；接线变化后重新核对 |

## WLAN 扫描返回值

当前 `network.WLAN(network.STA_IF).scan()` 返回列表，每项为
`(ssid_bytes, bssid_bytes, channel, rssi, security, hidden)`。
ESP32-S2 仅 2.4 GHz；security 使用基线固件的 ESP-IDF 5.5.2 枚举，
security为整数枚举；应用应为未知值提供可读表示。
未知枚举保留为 `AUTH(n)`；SSID 是不可信字节串，应限制长度并转义控制字符。
当前绑定的 hidden 字段固定假；空 SSID 可标记隐藏，但不能恢复真实名称。
某些底层失败也返回空列表，不能把空列表直接解释为周围没有热点。
原生 scan 同步阻塞，Python 无硬超时/即时取消，协作预算只能在返回后检查。

> 当前固件的Python epoch为1970，`time.time()` 与 `gmtime()` 语义一致；
> 不要手工补偿 2000/1970 差值，也不要给 `hw_rtc_set()` 传本地时间。
