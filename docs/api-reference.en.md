# API reference

[简体中文](api-reference.md) | English

Firmware v1.10.45 / SDK v2.4.0 / MicroPython v1.29.0.
The built-in modules and SDK contracts define the actual API. The four topic `.py`
files are readable indexes for developers; do not deploy them or use them to
replace built-in modules. Detailed contracts linked below currently use Chinese;
the `.pyi` files provide signatures and type information.

| Topic | Actual interface | Reference |
| --- | --- | --- |
| Display and input | `appui.open()`, `appui.capabilities()`, `Session` methods | [display.py](../sdk/api/display.py), [appui.pyi](../sdk/api/appui.pyi), [contract](../sdk/docs/APPUI.md) |
| Network | MicroPython `network.WLAN`; feature-detected PWKS2 extensions | [network.py](../sdk/api/network.py), [native API selection](../sdk/docs/ESPCTRL.md) |
| Device state | Public `apphw.hw_*` functions | [apphw.pyi](../sdk/api/apphw.pyi), [firmware contract](../sdk/docs/FIRMWARE_API.md) |
| Password management | Device menus and confirmed web operations; no public SDK credential CRUD API | [password_manager.py](../sdk/api/password_manager.py) |
| TOTP | TOTP linked to device accounts; no public SDK secret-reading or code-generation API | [totp.py](../sdk/api/totp.py) |
| Clock faces | `API_VERSION = 1`, `update(ctx)` | [clock-face contract](../sdk/docs/CLOCKFACE.md) |
| GPIO / I²C / SPI / UART | MicroPython `machine` | [external hardware](../sdk/docs/EXTERNAL_HARDWARE.md) |

## Drawing and input

```python
import appui
with appui.open("My app", fps=15) as ui:
    ui.clear()
    ui.text(2, 8, "Hello", size=12)
    ui.present()
```

`ui.wait_event(50)` returns an event or `None`. Event types include `F1`, `F2`,
`F3`, `ENCODER`, `ENCODER_PRESS`, and `CLOSED`. Handle `CLOSED` and F1 exit before
other input. A `with` block closes the UI session on exit.

For menus, a positive encoder value moves to the previous item; a negative value
moves to the next item. Apply the full number of steps, then constrain the index
to the valid range. Apps may define different semantics for their own values.

## Public device functions

- `apphw.hw_security_unlocked()`: whether the local device is unlocked.
- `apphw.hw_usb_sd_state()`: `0` local, `1` exported to the computer, `2` reclaiming.
  Access the card only in the local state.
- `apphw.hw_battery_voltage()`: battery voltage, or `None` on failure, without
  reconfiguring the system ADC.
- `apphw.hw_result_set(title, items, details=None)`: system result page for a
  completed finite task.
- `apphw.hw_white_led_set(percent)`: controlled white LED brightness; turn it off
  when your app exits if appropriate.

Use native `apphw` functions with the positional arguments specified in their
contracts; keyword argument support must not be assumed.

## Credentials and execution environment

`password_manager.py` and `totp.py` document the lack of public script interfaces
for those operations; they contain no invented implementation or internal-service
wrappers. Internal modules such as `account_service`, `_totp`, and secure-volume
paths are not stable SDK contracts.

Apps share the system VM and filesystem and must be trusted. API documentation
does not establish a permission sandbox.

## Timing and cleanup

A clock-face `update(ctx)` runs at most once per second. All sensor transactions
and drawing in a single callback must finish within one second. An ordinary app
must close its own peripherals, files, and UI session. Use bounded timeouts and
`finally` cleanup. Python exceptions, UI closure, and garbage collection cannot
forcibly interrupt an arbitrary blocking native call.
