# PWKS2 Playground SDK

简体中文 | [English](README.en.md)

**SDK v2.4.0** · 最低固件合同 **v1.10.33** · 配套固件 v1.10.56 · MicroPython v1.29.0。

允许免费开发、修改和发布商业或非商业小程序，小程序可以闭源；详见[SDK使用许可](docs/LICENSE.md)。

## 第一个应用

在仓库根目录复制 `sdk/examples/hello_world.py` 到 `sdk/sdcard/playground/hello_world.py`。
随后在本sdk目录操作：

```sh
python3 tools/verify.py
python3 tools/deploy.py /run/media/USER/CARD --dry-run
python3 tools/deploy.py /run/media/USER/CARD
```

替换实际TF根目录。通过设备USB SD传输后安全弹出，恢复本地挂载，再从Playground运行。
F1退出Hello World。普通应用开发无需重新编译或烧录设备。

## 目录

| 目录 | 用途 |
| --- | --- |
| api/*.pyi | 真实固件模块的编辑器/AI类型提示，不部署 |
| api/display.py、network.py、password_manager.py、totp.py | 四个主题的参考索引，不是设备新增模块，也不部署 |
| examples | 十份基础、交互、诊断和表盘示例，按需选择 |
| docs | 完整开发合同、绘图/事件、外设与表盘指南 |
| sdcard | 应用及数据部署模板，默认不预装完整应用 |
| lib | 固件已冻结wifi_frames的对应源码，不由部署工具安装 |
| tools、tests | 主机部署、验证和打包，不部署到设备 |

绘图实际使用`import appui`，网络实际使用MicroPython `import network`。
不要把api目录加入设备sys.path；其中network.py不应遮蔽原生network模块。
账号与TOTP目前没有稳定公开的脚本CRUD/密钥访问接口，主题索引不会伪造实现。

详细指南见[开发者指南](docs/DEVELOPER_GUIDE.md)、[API导航](docs/README.md)、
[绘图与输入](docs/APPUI.md)、[外部接口](docs/EXTERNAL_HARDWARE.md)和[表盘](docs/CLOCKFACE.md)。

## 使用与分享

只运行可信代码，处理CLOSED/F1和异常，释放自己申请的资源。
应用和系统共享VM和存储，交互应用会暂停后台FIDO2。
SDK免费开发授权覆盖自有基础示例；小程序不要求开源。第三方另有许可时保留其声明。
本目录可以独立复制和打包：

```sh
python3 tools/package.py
python3 tools/package.py --check
```

生成的独立SDK压缩包仍以playground为根目录，便于沿用现有部署说明。
本仓库整理增加主题索引、Hello World和许可文本，固件API版本保持不变。
