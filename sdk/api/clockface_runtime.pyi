"""PWKS2 clockface API 1; firmware 1.10.33. Editor hints; do not deploy."""
from typing import TypedDict
import framebuf

class ClockInfo(TypedDict):
    time: str
    date: str
    voltage_mv: int | None
    charging: bool

class Context:
    """Host-owned context passed to setup/update/close; do not construct it."""
    pixels: bytearray  # 1024 bytes, 128x64 MONO_HLSB; keep buffer identity/size.
    canvas: framebuf.FrameBuffer
    info: ClockInfo  # Snapshot refreshed before update; time is already local.
    events: tuple[tuple[str, int], ...]  # ENCODER: signed steps; ENCODER_PRESS: 0.
    events_dropped: int  # Dropped queue entries / upstream overflow notifications this batch.
    tick: int  # 0 in setup, 1 in first update; not elapsed seconds.
    def clear(self, color: int = 0) -> None: ...
    def text(self, text: str, x: int, y: int, size: int = 10) -> None: ...
    def gpio(self, pin: int) -> int: ...  # GPIO1..5, digital input only.
    def i2c(self, address: int, write: bytes = b'', read: int = 0) -> bytes: ...
    def spi(self, data: bytes, cs: int = 3) -> bytes: ...  # Fixed mode0, 1MHz.
    def uart(self, read: int = 64, write: bytes = b'', baudrate: int = 9600) -> bytes: ...
