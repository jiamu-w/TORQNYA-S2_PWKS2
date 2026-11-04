# 读写 Wi-Fi 校时配置

适用SDK v2.4.0 / 固件v1.10.33。配置优先级如下。

| 路径 | 用途和优先级 |
| --- | --- |
| `/sd/key/.wifi.json` | 当前优先配置，存放于key.img加密卷；USB网页管理保存于此 |
| `/sd/time_sync.json` | 根目录明文备用配置，仅当优先配置不存在时使用 |

两者内部都是相同格式的UTF-8 JSON，可由用户信任的专用Python配置程序编辑。
密码不保存在内部NVS。网页管理使用USB网卡，不建立Wi-Fi热点。
**优先配置存在时，修改根目录JSON不会改变实际校时配置。** 优先文件损坏或不可访问时报告错误，
不会静默绕过它使用根目录配置；不要自动删除、复制或迁移任何一份。
普通小程序仍只访问自身数据；下文访问key卷是用户明确选择的Wi-Fi配置用途，须由可信代码执行。

## 数据格式

```json
{
  "version": 1,
  "ntp_host": "pool.ntp.org",
  "networks": [
    {"name": "Home", "ssid": "Home-WiFi", "password": "home-password"},
    {"name": "Office", "ssid": "Office-WiFi", "password": "office-password"},
    {"name": "Guest", "ssid": "Open-WiFi", "password": ""}
  ]
}
```

| 字段 | 规则 |
| --- | --- |
| `version` | 整数 1；省略时按 1 读取 |
| `ntp_host` | 全局 NTP 域名或地址，1～253 个无空白 ASCII 字符；可省略，默认 `pool.ntp.org` |
| `networks` | 0～24 个网络，顺序就是设备菜单顺序；空数组表示未配置 |
| `name` | 可选显示名称，UTF-8 最多 64 字节，不可全空白；省略时显示 SSID。建议短英文 |
| `ssid` | 精确匹配，UTF-8 编码 1～32 字节；不可含空字符，不自动删空格 |
| `password` | 字符串，UTF-8 最多 64 字节，不可含空字符；省略或空字符串表示空密码 |

个人 WPA/WPA2 密码通常为 8～63 个 ASCII 字符，或 64 位十六进制 PSK。
配置通过结构校验不代表密码正确，最终以设备连接结果为准。
设备只连接自身支持的 2.4 GHz 网络，企业认证和网页认证不在本功能范围。

整个文件最多 **8192 字节**，包括说明。`_instructions`、`_examples` 及其他自定义字段
不会当作网络；修改时可以保留这些字段。标准 JSON 不支持 `#`、`//` 注释或末尾多余逗号。
首次进入Wi-Fi校时时，优先文件不存在且根目录配置也不存在，固件才创建根目录英文空模板。
将示例复制到 `networks` 并填写自己的信息。已有文件、错误文件均不自动覆盖。

## Python 读取和修改

以下内容是脚本片段，适用于已有的 Playground 程序。可以直接使用标准 `json` 和文件接口，
不依赖主机仓库或固件私有模块：

```python
import json
import os
import apphw

SECURE_PATH = "/sd/key/.wifi.json"
LEGACY_PATH = "/sd/time_sync.json"


def check_local_access():
    if (not apphw.hw_security_unlocked()
            or apphw.hw_usb_download_active()
            or apphw.hw_usb_sd_state() != 0):
        raise RuntimeError("Unlocked local TF required")


def selected_path():
    check_local_access()
    try:
        os.stat(SECURE_PATH)
        return SECURE_PATH
    except OSError as exc:
        if not exc.args or exc.args[0] != 2:
            raise
    return LEGACY_PATH


def set_network(name, ssid, password):
    check_local_access()
    path = selected_path()
    with open(path, "r") as source:
        config = json.load(source)

    # 保留文件中的说明、NTP 设置和其他网络，按 name 修改或追加一项。
    networks = config.setdefault("networks", [])
    entry = {"name": name, "ssid": ssid, "password": password}
    for index, old in enumerate(networks):
        if old.get("name") == name:
            networks[index] = entry
            break
    else:
        if len(networks) >= 24:
            raise ValueError("At most 24 networks")
        networks.append(entry)

    # 先写临时文件，校验后替换。FAT 文件替换并非完整掉电事务，重要配置先备份。
    temporary = path + ".new"
    check_local_access()
    with open(temporary, "w") as target:
        json.dump(config, target)
    os.sync()
    with open(temporary, "rb") as source:
        data = source.read(8193)
    if len(data) > 8192:
        raise ValueError("Configuration exceeds 8192 bytes")
    json.loads(data)
    check_local_access()
    if selected_path() != path:
        raise RuntimeError("Wi-Fi configuration source changed; retry")
    os.rename(temporary, path)
    os.sync()
```

调用示例：`set_network("Home", "My-WiFi", "my-password")`。
不要打印密码或把密码发布到 OLED/串口；由程序自行确保字段符合上表约束。
不在其他线程同时改写此文件。写入时使用上面的`networks`格式。
脚本写入失败时检查并处理 `.new` 文件；成功后重新进入 Wi-Fi 校时列表。
示例不创建配置文件；先通过USB网页管理保存优先配置，或先进入校时菜单生成根目录模板。
key卷未就绪时应先完成安全存储初始化；本片段不挂载或打开加密镜像。

## 设备端使用

进入 **System → Time → Wi-Fi sync** 后，选择网络，再按 F3 或滚轮开始校时。
进入列表不会联网，也不会扫描热点。列表序号按文件排列；OLED 不支持的字符显示 `?`，
网络连接仍使用原始 SSID。F1 返回 Time adjust，再按 F1 返回 System。

设备会检查列表显示后文件是否改变。若改变，显示 `WIFI CHANGED` 并重新读取列表，
用户必须再次选择，不会悄悄使用同一序号对应的新网络。

用户选择哪个网络，就只尝试该网络，不自动轮换其他网络。
已有 STA 连接的 SSID 与选择相同可以复用并保留；不同或正在被其他程序使用时报告
`WIFI IN USE`，不替换已有连接。由校时功能临时开启的 STA 在结束后关闭。

| 提示 | 含义 |
| --- | --- |
| `EDIT WIFI FILE` | 网络数组为空，编辑当前优先级选中的配置文件 |
| `WIFI CONFIG ERR` | JSON、字段、数量或文件大小不符合要求 |
| `WIFI FILE MISS` / `WIFI FILE ERR` | 文件不存在 / 无法访问或创建 |
| `WIFI CHANGED` | 选择后文件改变，列表已刷新，需重新选择 |
| `WIFI SELECT` | 尚无有效选择 |
| `USB SD BUSY` | TF 卡当前由电脑使用 |
| `WIFI IN USE` | 其他程序已占用 STA，或已连接另一网络 |
| `WIFI TIMEOUT` / `WIFI CONN ERR` | 连接超时 / 连接失败 |
| `NTP ERR` / `RTC WRITE ERR` | 时间服务器请求失败 / RTC 写入失败 |
| `TIME SYNCED` | RTC 和系统时间更新完成 |

连接等待最多 20 秒，NTP UDP 请求超时 3 秒；域名解析仍受底层 DNS 重试控制，
总耗时可能超过 23 秒。校时在系统工作任务和 Running 弹窗中完成，暂时暂停 FIDO，结束后恢复。

电脑编辑根目录配置使用System → USB & Web → USB SD；编辑已有优先配置使用System → USB & Web → USB Key，
其导出卷根目录中的文件名为 `.wifi.json`。也可通过USB网页管理修改优先配置。
修改完成后安全弹出，等待存储恢复Off/本地，再重新进入校时列表。
