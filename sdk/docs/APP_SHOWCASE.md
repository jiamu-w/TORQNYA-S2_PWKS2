# PWKS2 应用展示与安装目录

核对日期：2026-10-30；SDK v2.4.0 / 固件源码 v1.10.33。
本目录依据本包实际文件，区分可部署应用、开发示例和表盘。这里的“随包提供”不等于出厂 TF 卡必定已安装；以设备实际文件为准。

## 从例程看见开发能力

| 示例 | 交互或用途 | 安装方法 |
| --- | --- | --- |
| [interactive_demo.py](../examples/interactive_demo.py) | 旋钮移动矩形；F3/滚轮按下切换填充；F2 复位；F1 退出。包含文字、线、点与位图 | 复制到 `sdcard/playground/` 后部署；首行 appui 标记必须保留 |
| [hello_results.py](../examples/hello_results.py) | 有限任务完成后提交系统只读结果列表 | 复制到 `sdcard/playground/` 后部署 |
| [espctrl_diagnostics.py](../examples/espctrl_diagnostics.py) | 查询 PWKS2 固件信息和静态保留资源 | 需编入 espctrl；资源表不等于实时所有权追踪 |
| [wifi_frame_lab.py](../examples/wifi_frame_lab.py) | 原始 802.11 帧构造实验，默认仅离线构造 | 按[实验说明](WIFI_RAW_TX.md)选择能力和条件；发送受底层驱动约束 |

例程用于学习和二次开发，部署工具不会自动把 `examples/` 安装进菜单。传感器读数页、小游戏和计数器可以从交互示例扩展，但必须有对应代码与验证记录才能列为已交付应用。

## 自定义表盘与传感器模板

| 文件 | 展示内容 | 外设条件 |
| --- | --- | --- |
| [clockface_demo.py](../examples/clockface_demo.py) | 时间、日期、电压 | 无外接模块 |
| [clockface_gpio.py](../examples/clockface_gpio.py) | 外部 GPIO 电平 | 按模板说明接线 |
| [clockface_i2c.py](../examples/clockface_i2c.py) | I²C 有限事务模板 | 默认不发送事务；配置实际器件地址、命令和数据解释 |
| [clockface_spi.py](../examples/clockface_spi.py) | SPI 有限事务模板 | 默认不发送事务；需适配实际协议和 CS |
| [clockface_uart.py](../examples/clockface_uart.py) | UART 有限收发模板 | 默认不发送事务；需配置外设；不保证连续接收 |

表盘使用网页 **表盘** 页上传 UTF-8 `.py`，最大 16KiB；设备 F3 确认后存入独立 Flash，一次安装一份。删除后恢复默认。每秒最多调用一次 `update(ctx)`，回调必须在一秒内完成；完整流程和恢复方法见[第三方表盘指南](CLOCKFACE.md)。

## 分享自己的作品

将入口放进 `sdcard/playground/`，将数据放进 `sdcard/playground_data/<app_id>/`；附操作说明和资源释放方法。表盘单独交付源码，不按 TF 应用部署。先阅读[开发者指南](DEVELOPER_GUIDE.md)，正式接口以[appui](APPUI.md)、[固件 API](FIRMWARE_API.md)和[外部硬件](EXTERNAL_HARDWARE.md)为准。
