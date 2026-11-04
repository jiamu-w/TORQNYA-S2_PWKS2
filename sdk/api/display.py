"""绘图API参考索引，供编辑器和AI阅读，不是设备端display模块。

实际调用：import appui；with appui.open(title, fps=15) as ui: ...
完整签名以同目录appui.pyi和SDK docs/APPUI.md为准，不将本文件部署到TF卡。
"""
REFERENCE_ONLY = True
FIRMWARE_MODULE = "appui"
PUBLIC_API = {
    "appui.open": "open(title='', fps=15) -> Session",
    "appui.capabilities": "capabilities() -> dict",
    "Session.clear": "clear(color=0)",
    "Session.text": "text(x, y, text, color=1, size=10)",
    "Session.pixel": "pixel(x, y, color=1)",
    "Session.line": "line(x0, y0, x1, y1, color=1)",
    "Session.rect": "rect(x, y, w, h, color=1, fill=False)",
    "Session.bitmap": "bitmap(x, y, w, h, data, transparent=None)",
    "Session.present": "present() -> int",
    "Session.wait_event": "wait_event(timeout_ms=50) -> tuple | None",
    "Session.running": "running() -> bool",
    "Session.close": "close() -> None",
}
EVENTS = ("ENCODER", "ENCODER_PRESS", "F1", "F2", "F3", "CLOSED")
