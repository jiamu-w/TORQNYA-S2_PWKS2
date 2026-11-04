"""Clockface API 1: configure a device's full-duplex SPI request before use.

Fixed mode 0, 1MHz, 8-bit MSB. CS defaults to EX_IO3 (#12 / GPIO3).
REQUEST must include command/address/dummy bytes required by your device.
"""
API_VERSION = 1
REQUEST = None  # Replace with 1..256 bytes from your device's protocol.
CS_PIN = 3


def update(ctx):
    ctx.clear()
    ctx.text(ctx.info['time'], 8, 0, size=24)
    if REQUEST is None:
        ctx.text('Configure SPI', 8, 36, size=12)
        return
    try:
        response = ctx.spi(REQUEST, cs=CS_PIN)
        ctx.text('SPI raw bytes', 8, 32, size=12)
        raw = ' '.join('%02X' % value for value in response[:4])
        ctx.text(raw, 8, 50, size=10)
    except OSError:
        ctx.text('SPI read error', 8, 36, size=12)
