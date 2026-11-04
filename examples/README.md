# 二次开发示例

简体中文 | [English](README.en.md)

示例源码位于[sdk/examples](../sdk/examples)，不在本目录重复保存同一份代码。

| 示例 | 用途 |
| --- | --- |
| [hello_world.py](../sdk/examples/hello_world.py) | Hello World；F1退出的最小交互应用 |
| [interactive_demo.py](../sdk/examples/interactive_demo.py) | 文字、位图、矩形、按钮及编码器交互 |
| [hello_results.py](../sdk/examples/hello_results.py) | 有限任务及系统结果页 |
| [espctrl_diagnostics.py](../sdk/examples/espctrl_diagnostics.py) | 固件和静态资源信息 |
| [wifi_frame_lab.py](../sdk/examples/wifi_frame_lab.py) | 默认离线的802.11帧构造 |
| [clockface_demo.py](../sdk/examples/clockface_demo.py) | 时间、日期和电压表盘 |
| [clockface_gpio.py](../sdk/examples/clockface_gpio.py) | GPIO表盘模板 |
| [clockface_i2c.py](../sdk/examples/clockface_i2c.py) | 有限I²C事务表盘模板 |
| [clockface_spi.py](../sdk/examples/clockface_spi.py) | 有限SPI事务表盘模板 |
| [clockface_uart.py](../sdk/examples/clockface_uart.py) | 有限UART收发表盘模板 |

普通应用按需复制到TF卡playground目录；表盘通过网页安装。
模板中的外设协议需要按真实器件配置，主机检查不等于实机验收。
你可以修改这些基础示例并发布自己的商业或闭源小程序，见[许可](../LICENSE)。
另行提供的独立应用及第三方码库保留其随包许可证，不并入本仓库的专有许可。
