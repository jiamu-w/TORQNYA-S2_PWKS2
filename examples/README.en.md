# Development examples

[简体中文](README.md) | English

Sources live in [sdk/examples](../sdk/examples); this directory provides an index
without duplicating the code.

| Example | Purpose |
| --- | --- |
| [hello_world.py](../sdk/examples/hello_world.py) | Minimal interactive Hello World; F1 exits |
| [interactive_demo.py](../sdk/examples/interactive_demo.py) | Text, bitmaps, rectangles, keys, and encoder |
| [hello_results.py](../sdk/examples/hello_results.py) | Finite task and system results |
| [espctrl_diagnostics.py](../sdk/examples/espctrl_diagnostics.py) | Firmware and static resource information |
| [wifi_frame_lab.py](../sdk/examples/wifi_frame_lab.py) | 802.11 frame construction; offline by default |
| [clockface_demo.py](../sdk/examples/clockface_demo.py) | Time, date, and battery voltage |
| [clockface_gpio.py](../sdk/examples/clockface_gpio.py) | GPIO clock-face template |
| [clockface_i2c.py](../sdk/examples/clockface_i2c.py) | Bounded I²C clock-face transactions |
| [clockface_spi.py](../sdk/examples/clockface_spi.py) | Bounded SPI clock-face transactions |
| [clockface_uart.py](../sdk/examples/clockface_uart.py) | Bounded UART clock-face transfers |

Copy selected ordinary apps to the TF card's `playground/` directory; install
clock faces through the web interface. Adapt template protocols to the actual
peripheral. Host checks are not on-device acceptance tests.

You may modify the project-owned basic examples for commercial or closed-source
apps under the [license](../LICENSE.en.md). Separately supplied standalone apps
and third-party libraries retain their accompanying licenses.
