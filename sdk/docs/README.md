# Playground API 与专题导航

简体中文 | [English](README.en.md)

SDK v2.4.0；固件v1.10.33 / MicroPython v1.29.0。
第一次编写应用从[开发者指南](DEVELOPER_GUIDE.md)开始；本页只索引正式合同，
不重复部署流程。示例入口见[示例目录](APP_SHOWCASE.md)。

| 任务 | 正式文档 |
| --- | --- |
| 程序组织、停止、资源清理与底栏约定 | [开发规范](DEVELOPMENT.md) |
| apphw、Busy、结果页、HID、随机数与GC | [固件API](FIRMWARE_API.md) |
| 板载白光LED调光、红外LED脉冲发射与清理 | [白光LED](FIRMWARE_API.md#白光-led) / [红外LED](FIRMWARE_API.md#红外-led) |
| 屏幕、按钮和编码器事件 | [appui API 1](APPUI.md) |
| GPIO、I²C/SPI/UART接线与系统保留资源 | [外部14针接口](EXTERNAL_HARDWARE.md) |
| 锁屏表盘生命周期、Context与外设事务 | [表盘API 1](CLOCKFACE.md) |
| 产品元数据、资源说明与原生API替代 | [espctrl API 2](ESPCTRL.md) |
| 802.11帧构造与显式单帧发送 | [无线实验](WIFI_RAW_TX.md) |
| 已保存的Wi-Fi校时网络配置 | [Wi-Fi配置](WIFI_CONFIG.md) |
| 固件、模块与能力要求 | [运行环境](COMPATIBILITY.md) |
| 当前主机验证与实机边界 | [验证说明](VALIDATION.md) |

GPIO、PWM、总线、ESP-NOW和通用诊断优先使用固件已有的MicroPython接口；
模块存在不代表系统资源可被重配。`resource_status()`不提供动态资源锁或自动清理。

编辑器类型提示位于`api/`，不要部署到设备。版本元数据见[sdk.json](../sdk.json)。
