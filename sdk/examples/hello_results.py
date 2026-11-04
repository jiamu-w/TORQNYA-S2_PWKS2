"""Finite result-page example, PWKS2 v1.4.1 / MicroPython v1.29.0.

Requires unlocked local SD; dependencies: apphw and frozen busy.
No GPIO, files, network, HID or threads. No button cancellation needed.
Two voltage/state reads, then return; no loops or blocking waits of our own.
Busy GUI readiness can take up to 2 seconds. No owned resources to release.
Publishes an English OLED list; physical device acceptance pending.
"""
import apphw
from busy import Busy

APP_ID = "hello_results"
APP_NAME = "Hello"
APP_VERSION = "1.0.0"
APP_MODE = "blocking"
APP_RESOURCES = ("Result UI",)


def main():
    if (not apphw.hw_security_unlocked() or apphw.hw_usb_download_active()
            or apphw.hw_usb_sd_state() != 0):
        raise RuntimeError("Unlocked local SD required")
    if not hasattr(apphw, "hw_result_set"):
        raise RuntimeError("Firmware result API required")
    with Busy():
        voltage = apphw.hw_battery_voltage()
        battery = "Unavailable" if voltage is None else "%.2f V" % voltage
        charging = "Yes" if apphw.hw_charging() else "No"
        apphw.hw_result_set(
            "Hello", ["Battery " + battery, "Charging " + charging],
            ["Read-only battery voltage", "Charging status"],
        )


if __name__ == "__main__":
    main()
