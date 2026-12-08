# 快速开始

简体中文 | [English](getting-started.en.md)

适用PWKS2 / ESP32-S2，配套固件v1.10.56，USB产品名TORQNYA-S2。

[图文说明书](user-manual-illustrated.md) · [完整参考手册](user-manual.md)

## 1. 开机和解锁

正常启动先显示全屏猫咪动画，然后进入锁屏时钟。
按左下F3进入PIN输入，按右下F1可以返回表盘。新初始化设备默认PIN为1234；已有设备使用自己的PIN。
三个功能键从左至右为F3、F2、F1；底栏显示动作名称，与下方实体键对应。

![锁屏](images/clock.png)

首次使用安全存储时准备合适的TF卡，解锁后进入System → Storage → Create secure storage，创建64MiB key.img。
每次解锁后设备都会检查已有镜像。如显示 `Key image cannot open`，按 **Keep** 保留旧镜像，或按 **Rebuild** 确认创建空卷。重建需要额外 64 MiB 空间，账号和凭据要从事先导出的加密备份恢复。创建期间保持供电，按 OLED 的 `Init K …%` 查看进度。
System → Security → Change PIN用于修改PIN；校准时间后再使用TOTP。

## 2. 升级固件

在GitHub Releases下载对应版本的固件ZIP和适合电脑平台的官方esptool工具。
升级前从网页导出统一加密备份，并单独保存八词口令。
安全弹出电脑上的设备磁盘，进入 **System → Device → USB FW Update**，再确认重新枚举的 ROM 下载串口。

旧的 v1.10.55 设备请先看下方的[专用升级步骤](#从-v11055-升级到-v11056)。使用其他受支持版本时，按随包说明选择安装方式。

解压固件包，在其目录按随包README操作：

```sh
python3 flash.py --check
bash flash.sh --port /dev/ttyACM0
```

Windows使用 `flash.cmd --port COM7`，端口按实际情况替换。
默认只更新应用；首次安装或分区表不同的旧版本按随包指南使用 `--full`。
本包只适用于当前PWKS2的ESP32-S2硬件，不能烧录到ESP32-S3或nRF52840。

### 从 v1.10.55 升级到 v1.10.56

1. 在旧固件上用正确 PIN 解锁一次，清零累计失败次数，再保存统一加密备份及八词口令。已有累计次数会在升级后保留，达到 9 次会在新固件首次启动时触发密钥擦除。
2. 使用维护者提供的专用 PIN 日志升级工具，先执行它的只读 `--check`，确认分区布局及计划写入范围，再执行升级。这个版本新增 PIN 日志分区，通用应用更新和 `--full` 都无法识别或迁移该区域的旧 LittleFS 数据。
3. 如果设备已经显示 `PIN GUARD DATA ERROR`，保留 Flash 和 TF 卡数据，使用同一专用工具检查。确认正常解锁后，再检查账号和 FIDO2 是否可用。

## 3. 安装Hello World

从本仓库根目录执行：

```sh
cp sdk/examples/hello_world.py sdk/sdcard/playground/hello_world.py
python3 sdk/tools/verify.py
python3 sdk/tools/deploy.py /run/media/USER/CARD --dry-run
python3 sdk/tools/deploy.py /run/media/USER/CARD
```

目标是实际挂载的原始TF卡根目录。也可以手动将单个示例复制到TF卡 `playground/`。
通过设备USB SD传输后，在电脑安全弹出，等待设备恢复本地挂载，再从Playground运行Hello World。
不要部署到USB Key，也不要将整个SDK、api参考文件或主机工具复制到应用目录。

## 4. 网页和备份

System → USB & Web → Web configuration进入USB直连网页管理，地址以设备显示为准。
网页可以管理账号、FIDO备注、Wi-Fi配置、自定义表盘及统一加密备份。
连续15分钟没有网页用户操作时会话到期，后台轮询不延长会话。
导出时设备生成八词口令；恢复时输入原口令并覆盖目标设备的相关凭据数据。

![网页备份](images/web-backup-zh.png)

继续阅读[开发指南](playground-guide.md)、[API参考](api-reference.md)或[硬件规格](hardware-spec.md)。
