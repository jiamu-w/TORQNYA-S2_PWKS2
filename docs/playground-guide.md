# Playground 开发指南

简体中文 | [English](playground-guide.en.md)

在兼容固件上，应用就是TF卡中的Python源码。普通开发只编辑、验证、复制和运行，不需要编译主固件。
配套SDK v2.4.0，固件v1.10.56；SDK最低合同仍为v1.10.33。

## 选择程序形式

| 形式 | 入口与安装 |
| --- | --- |
| 有限任务 | 执行一次、提交结果并返回；TF卡playground目录 |
| 交互应用 | 首行 `# pwks2: appui`；用appui会话绘图和等待事件 |
| 自定义表盘 | `API_VERSION = 1`、`update(ctx)`；通过网页上传单文件 |

[Hello World](../sdk/examples/hello_world.py)是最小交互示例，按右下F1退出。
[更多示例](../examples/README.md)包含绘图、诊断、结果页和外部总线表盘模板。

## AI辅助开发

把需求、本页、[API参考](api-reference.md)及相关SDK合同交给AI。
输入包含目标固件、程序形式、屏幕尺寸、实体按键、外设型号、GPIO/总线、超时及退出行为。
不向AI提供真实凭据、PIN、密钥或备份。

可用提示词：

```text
请依据PWKS2 SDK编写MicroPython交互应用，首行必须是 # pwks2: appui。
使用128×64单色画布；旋钮改变数值，F3加一，F2清零，F1退出。
先处理CLOSED/F1，再处理其他事件；使用with appui.open和wait_event(50)。
画面变化后才present，不创建无限忙等、后台线程或未声明的硬件操作。
底栏y=53～63只写动作名，左F3、中F2、右F1。
使用真实公开API；不存在的接口请指出，不要虚构。
交付完整源码、安装位置、依赖、超时、退出清理和验证步骤。
```

## 验证与部署

从仓库根目录：

```sh
cp sdk/examples/hello_world.py sdk/sdcard/playground/hello_world.py
python3 sdk/tools/verify.py
python3 sdk/tools/deploy.py /run/media/USER/CARD --dry-run
python3 sdk/tools/deploy.py /run/media/USER/CARD
```

复制目标为原始TF卡根目录；安全弹出USB SD后等待设备恢复本地挂载。
部署工具默认不覆盖不同内容，不删除已有文件；需要覆盖前先备份。
应用的数据放 `playground_data/<app_id>/`，SDK类型提示和api主题索引不部署。

## 生命周期

使用with管理界面，自己的GPIO、SPI、UART、文件等由finally释放。
不直接初始化系统OLED/RTC I²C、TF SPI或电池ADC。
表盘单次update必须在一秒内完成，用户按实际传感器协议设定有限事务。
交互应用运行期间暂停后台FIDO2，应用与系统共享VM和存储。

完整开发合同、类型提示和主机工具仍在[sdk目录](../sdk/README.md)；SDK可以独立复制和打包。
主机检查仅验证语法与模拟行为，实机还需验证再次运行、退出、异常、低内存与外设失败。

## 发布自己的作品

你可以免费或收费发布小程序，并选择闭源或开放源码。SDK使用许可不要求公开应用源码。
随应用分发必要SDK片段时保留许可；第三方代码继续按其原许可处理。
详见[SDK许可](../LICENSE)。
