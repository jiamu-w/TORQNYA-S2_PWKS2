# 运行环境与能力要求

**SDK v2.4.0** · 固件基线 **PWKS2 v1.10.33** · MicroPython v1.29.0。

| 功能 | 要求与公开接口 |
| --- | --- |
| 普通有限任务 | apphw、Busy与结果页；执行后返回 |
| 交互应用 | 固件启用appui；appui API 1，首行标记及入口线程会话 |
| 锁屏表盘 | Clockface API 1；有效64KiB专用分区；网页安装单文件源码 |
| 产品元数据与板级资源查询 | 固件启用espctrl；API_VERSION 2 |
| 802.11帧构造 | wifi_frames API 1，纯离线构造 |
| 原始802.11单帧发送 | espctrl、已启用且合适的Wi-Fi接口；受IDF驱动参数与权限约束 |
| 外部IO与总线 | MicroPython原生模块；遵守引脚、控制器、电平与生命周期要求 |
| 白光LED GPIO17 | apphw.hw_white_led_set/get，已解锁且未下载；不用Pin/PWM重配 |
| 红外LED GPIO16 | machine.Pin与esp32.RMT；使用当前resolution_hz/tx_carrier接口，应用负责运行检查、等待与释放 |

启动前用`import`、`hasattr`及模块能力查询确认所需接口。版本号不能代替实际能力检测或硬件验证。
CPU、堆、复位及网络状态的接口选择见[原生接口](ESPCTRL.md#原生接口选择)。

应用与系统共享VM和存储，属于可信代码环境。交互应用会暂停后台FIDO2；
UI关闭不能强制终止阻塞代码，硬件与文件须由应用清理。

使用步骤见[开发者指南](DEVELOPER_GUIDE.md)，完整合同见[API导航](README.md)，
检查命令与实机边界见[验证说明](VALIDATION.md)。
