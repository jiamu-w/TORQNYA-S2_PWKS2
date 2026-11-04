"""Clockface API 1: connect a stable 3.3V digital signal to EX_IO4 (#11)."""
API_VERSION = 1
INPUT_PIN = 4  # ESP32-S2 GPIO number, not connector pin number.


def update(ctx):
    ctx.clear()
    ctx.text(ctx.info['time'], 8, 0, size=24)
    try:
        level = ctx.gpio(INPUT_PIN)
        label = 'IO%d: %d' % (INPUT_PIN, level)
    except OSError:
        label = 'IO read error'
    ctx.text(label, 8, 36, size=12)
    ctx.text('3.3V digital input', 8, 52, size=10)
