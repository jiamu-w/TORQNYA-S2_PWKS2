"""Clockface API 1: bounded UART window, NOT a complete packet parser.

Device TX1 (#14 / GPIO1) -> sensor RX; device RX2 (#13 / GPIO2) <- sensor TX.
Use 3.3V TTL and common ground. Sleep may lose bytes.
"""
API_VERSION = 1
REQUEST = None  # Set b'' for receive-only, or protocol query bytes (<=64).
BAUDRATE = 9600


def update(ctx):
    ctx.clear()
    ctx.text(ctx.info['time'], 8, 0, size=24)
    if REQUEST is None:
        ctx.text('Configure UART', 8, 36, size=12)
        return
    try:
        response = ctx.uart(read=32, write=REQUEST, baudrate=BAUDRATE)
        label = 'RX %d bytes' % len(response) if response else 'No UART data'
        ctx.text(label, 8, 32, size=12)
        if response:
            raw = ' '.join('%02X' % value for value in response[:4])
            ctx.text(raw, 8, 50, size=10)
    except OSError:
        ctx.text('UART read error', 8, 36, size=12)
