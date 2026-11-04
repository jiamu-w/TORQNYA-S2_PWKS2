# API 参考

简体中文 | [English](api-reference.en.md)

配套固件v1.10.45 / SDK v2.4.0 / MicroPython v1.29.0。
真实接口以固件内置模块及SDK正式合同为准；四个主题`.py`仅作可读索引，不部署到设备，也不替换同名原生模块。

| 主题 | 真实调用入口 | 本仓库参考 |
| --- | --- | --- |
| 绘图与交互 | `appui.open()`、`appui.capabilities()`、`Session`方法 | [display.py](../sdk/api/display.py)、[appui.pyi](../sdk/api/appui.pyi)、[完整合同](../sdk/docs/APPUI.md) |
| 网络 | MicroPython `network.WLAN`；PWKS2扩展按功能检测 | [network.py](../sdk/api/network.py)、[原生接口选择](../sdk/docs/ESPCTRL.md) |
| 设备状态 | `apphw.hw_*`公开函数 | [apphw.pyi](../sdk/api/apphw.pyi)、[固件API](../sdk/docs/FIRMWARE_API.md) |
| 密码管理 | 设备菜单与受确认的网页管理；SDK未公开凭据增删改查API | [password_manager.py](../sdk/api/password_manager.py) |
| TOTP | 设备账号关联TOTP；SDK未公开直接读取密钥/生成验证码API | [totp.py](../sdk/api/totp.py) |
| 表盘 | `API_VERSION = 1`，`update(ctx)` | [表盘合同](../sdk/docs/CLOCKFACE.md) |
| GPIO/I²C/SPI/UART | MicroPython `machine` | [外部接口](../sdk/docs/EXTERNAL_HARDWARE.md) |

## 绘图和输入

```python
import appui
with appui.open("My app", fps=15) as ui:
    ui.clear()
    ui.text(2, 8, "Hello", size=12)
    ui.present()
```

`ui.wait_event(50)`返回事件或None；事件包含F1/F2/F3、ENCODER、ENCODER_PRESS和CLOSED。
菜单中编码器正值选择上一项、负值选择下一项，按完整步数处理，再限制到有效范围。
应用自己的数值增减可以定义不同语义。首先处理CLOSED/F1退出；`with`确保界面会话关闭。

## 公开设备接口示例

- `apphw.hw_security_unlocked()`：当前本机解锁状态。
- `apphw.hw_usb_sd_state()`：0本地、1导出给电脑、2回收中；只有本地状态才访问卡。
- `apphw.hw_battery_voltage()`：电池电压，失败时None；不重新配置系统ADC。
- `apphw.hw_result_set(title, items, details=None)`：有限任务完成后的系统结果页。
- `apphw.hw_white_led_set(percent)`：受控白光LED亮度，退出按需关闭。

`apphw`原生函数按文档使用位置参数，不假定支持关键字参数。

## 账号、TOTP和安全边界

`password_manager.py`和`totp.py`明确记录SDK当前未公开的脚本接口，不提供假实现或转调内部服务。
不要把 `account_service`、`_totp`、安全卷路径等内部实现当成稳定SDK合同。
应用与系统共享VM和文件系统，是可信代码环境；API文档本身不构成权限沙箱。

## 时间与资源

表盘每秒最多调用一次update，单次包含读取传感器与绘图的执行必须在一秒内完成。
普通应用退出时释放自己申请的外设、文件及界面，保留超时和finally清理。
Python异常、界面关闭或GC不能强制终止任意阻塞原生调用。
