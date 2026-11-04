"""网络API参考索引，不是MicroPython原生network模块的替代品。

设备端实际使用import network及network.WLAN。
构造WLAN可能初始化驱动；应用须处理占用、异常与原先状态恢复。
不要部署本文件或把sdk/api加入设备sys.path。
"""
REFERENCE_ONLY = True
FIRMWARE_MODULE = "network"
PUBLIC_API = {
    "network.WLAN": "WLAN(network.STA_IF) or WLAN(network.AP_IF)",
    "WLAN.active": "active() -> bool; active(bool) changes driver state",
    "WLAN.isconnected": "isconnected() -> bool",
    "WLAN.status": "status([param])",
    "WLAN.config": "config(param) or config(**parameters); keys depend on firmware",
    "WLAN.scan": "scan() -> list; STA active required; errors are not an empty result",
}
NOTES = (
    "Use capability detection and the current firmware contract.",
    "Raw Wi-Fi TX is an explicit espctrl API subject to ESP-IDF driver limits.",
    "Wireless driver calls cannot be assumed forcibly interruptible from Python.",
)
