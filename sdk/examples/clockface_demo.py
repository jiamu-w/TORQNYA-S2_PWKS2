"""Install through the web Clock face page; this is not a Playground entry."""
API_VERSION = 1


def update(ctx):
    ctx.clear()
    ctx.text(ctx.info['time'], 8, 12, size=24)
    ctx.text(ctx.info['date'], 8, 44, size=10)
    voltage = ctx.info['voltage_mv']
    if voltage is not None:
        ctx.text('%d mV' % voltage, 8, 55, size=10)
    # For an attached sensor, issue one bounded transaction per update:
    # response = ctx.i2c(0x44, write=b'\x00', read=2)
    # level = ctx.gpio(4)
