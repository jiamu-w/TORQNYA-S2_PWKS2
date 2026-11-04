"""PWKS2 metadata plus existing gc API. No RF initialization/transmission."""
import gc
import apphw


def main():
    try:
        import espctrl
    except ImportError:
        raise RuntimeError("PWKS2 v1.10.22 with espctrl required")
    if espctrl.API_VERSION != 2:
        raise RuntimeError("espctrl API 2 required")
    firmware = espctrl.firmware_info()
    resources = espctrl.resource_status()
    rows = [
        "Firmware " + firmware["firmware"],
        "Build " + firmware["build_id"][:32],
        "Python free %d" % gc.mem_free(),
        "Python used %d" % gc.mem_alloc(),
        "External IO: " + resources["external_state"],
    ]
    for row in rows:
        print(row)
    apphw.hw_result_set("PWKS2 info", rows)


main()
