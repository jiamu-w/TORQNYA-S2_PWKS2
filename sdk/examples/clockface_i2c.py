"""Clockface API 1: two-tick measurement template, NOT a sensor driver.

Set ADDRESS, START_COMMAND and READ_BYTES from your sensor's protocol.
Requires a sensor supporting separate trigger/read transactions at 100kHz.
"""
API_VERSION = 1
ADDRESS = None  # Set a 7-bit address in 0x08..0x77.
START_COMMAND = b''  # Replace with a nonempty trigger command, <=32 bytes.
READ_BYTES = 2  # 1..128, as required by the sensor.


def setup(ctx):
    ctx.waiting = False
    ctx.sample = None
    ctx.status = 'No sample'


def update(ctx):
    if ADDRESS is None:
        ctx.status = 'Configure I2C'
    else:
        try:
            if not ctx.waiting:
                ctx.i2c(ADDRESS, write=START_COMMAND)
                ctx.waiting = True
                ctx.status = 'Measuring'
            else:
                ctx.sample = ctx.i2c(ADDRESS, read=READ_BYTES)
                ctx.waiting = False
                ctx.status = 'Raw bytes'  # Add CRC/unit conversion for your sensor.
        except OSError:
            ctx.waiting = False
            ctx.sample = None
            ctx.status = 'I2C read error'
    ctx.clear()
    ctx.text(ctx.info['time'], 8, 0, size=24)
    ctx.text(ctx.status, 8, 32, size=12)
    if ctx.sample is not None:
        raw = ' '.join('%02X' % value for value in ctx.sample[:4])
        ctx.text(raw, 8, 50, size=10)
