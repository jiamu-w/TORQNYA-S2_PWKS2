# PWKS2 开发者指南：从想法到可运行的 Python 工具

适用 SDK v2.4.0 / 固件源码 v1.10.33 / MicroPython v1.29.0；2026-10-30。
本指南回答如何用现有固件创造新功能。详细合同继续由[开发规范](DEVELOPMENT.md)、[固件 API](FIRMWARE_API.md)、[appui](APPUI.md)和[表盘指南](CLOCKFACE.md)维护。

## 1. 先选择应用形式

| 你的目标 | 程序形式 | 安装与运行 |
| --- | --- | --- |
| 读取一次设备、计算并显示结果 | 有限任务 `.py` | TF 卡 `playground/`，设备 Playground 启动 |
| 用旋钮和按键操作自己的界面 | 首行 `# pwks2: appui` 的交互应用 | TF 卡 `playground/`，设备 Playground 启动 |
| 替换开机和锁屏的时钟 | `API_VERSION = 1`、`update(ctx)` 表盘 | 网页上传，内部独立 Flash 保存 |

**应用开发通常只更新 Python 文件，无需编译或烧录。** 前提是设备已安装包含所需接口的兼容固件。增加未编入的原生模块、改变底层驱动或分区才需要固件开发。表盘分区的首次升级由设备维护者处理，上传源码不会自动创建分区。

电脑只需编辑器与 Python 3.10+ 来运行 SDK 工具；应用作者不用配置 ESP-IDF、MicroPython 交叉编译器或主固件工程，也无需让设备保持在线连接 AI 服务。

## 2. 用 AI 协助开发

### 给 AI 的输入

先提供本指南、[开发规范](DEVELOPMENT.md)、[固件 API](FIRMWARE_API.md)及与任务有关的专题。绘图应用再提供 [APPUI.md](APPUI.md)、[appui.pyi](../api/appui.pyi)和[交互示例](../examples/interactive_demo.py)；接线任务再提供[外部硬件](EXTERNAL_HARDWARE.md)，表盘任务使用 [CLOCKFACE.md](CLOCKFACE.md) 和对应 `clockface_*.py`。

类型提示和文档用于约束真实接口，不能把 `.pyi` 当作设备运行库。无需向 AI 提供 PIN、账号密码、TOTP 秘钥、FIDO 凭据、`key.img` 或真实备份；调试用虚构数据和已脱敏异常信息。

### 可直接复制的交互应用提示词

```text
请依据我提供的 PWKS2 SDK 文档，编写可直接部署的 MicroPython 交互应用。
环境：固件 v1.10.33、MicroPython v1.29.0、appui API 1、128×64 单色屏。
用途：旋转编码器增减计数，F3/编码器按下加一，F2清零，F1退出。
入口为 my_counter.py，首行必须是 # pwks2: appui，显式调用 main()。
使用 with appui.open(...)、ui.running() 和 ui.wait_event(50)。
先处理 CLOSED/F1，再处理其他输入；不要创建后台线程或无限忙等。
用 ui.text/rect/line 等已公开方法绘制，ui.present() 提交变化。
正文用可打印ASCII，底部y=53～63为10px动作文字，左F3、中F2、右F1；
屏幕只显示 Add、Reset、Exit 这样的动作名称，不显示F1/F2/F3编号。
无需访问凭据、Wi-Fi、USB、ADC、系统I²C或TF SPI。
请交付完整源码、复制路径、操作说明、依赖、退出清理和未验证事项。
不存在的接口请指出，不得虚构。给出适合此应用的验证步骤。
```

做外设应用时，补上模块型号、针号与 GPIO、3.3V 逻辑要求、地址/寄存器/协议、超时、最大传输量和退出电平。做表盘时明确只提供 `setup/update/close` 回调，不写自己的永久循环，单次预算包含首次加载与初始化。

### 生成后怎么迭代

1. 对照 `.pyi` 和正式文档检查函数名、参数、引脚及资源占用；删除 AI 虚构的接口。
2. 检查退出路径、超时和 `finally`。先验证纯显示/计算，再接外设。
3. 运行主机检查，复制到设备并验证首次运行、再次运行、返回菜单及异常清理。
4. 把实际操作、预期结果与脱敏 traceback 交给 AI，让它围绕具体失败修改；不要用“主机语法通过”代替设备测试。

AI 生成能力不等于设备已验证兼容任何外设。完整过程的主导者仍是开发者。

## 3. 写第一个可交互应用

将以下源码保存为 `sdcard/playground/my_counter.py`。这是计数器入门代码，不会自动加入本包预置应用。

```python
# pwks2: appui
import appui


def main():
    count = 0
    dirty = True
    with appui.open("Counter", fps=15) as ui:
        while ui.running():
            event = ui.wait_event(50)
            if event:
                kind, value = event
                if kind in ("CLOSED", "F1"):
                    break
                if kind == "ENCODER":
                    count = max(-999, min(999, count + value))
                elif kind in ("F3", "ENCODER_PRESS"):
                    count = min(999, count + 1)
                elif kind == "F2":
                    count = 0
                dirty = True
            if dirty:
                ui.clear()
                ui.text(2, 0, "MY COUNTER", size=12)
                ui.line(0, 16, 127, 16)
                ui.text(8, 23, str(count), size=24)
                ui.text(2, 53, "Add", size=10)
                ui.text(51, 53, "Reset", size=10)
                ui.text(106, 53, "Exit", size=10)
                ui.present()
                dirty = False


if __name__ == "__main__":
    main()
```

画面只在数值变化时提交；等待输入会让出调度。`with` 关闭界面，但接了 PWM、文件或外设的应用还需要自己的 `finally` 清理。

## 4. 复制文件，直接运行

在 SDK 的 `README.md` 所在目录操作：

```sh
# 使用现有模板时，二选一；也可以保存上节自己的源码。
cp examples/hello_results.py sdcard/playground/my_result.py
cp examples/interactive_demo.py sdcard/playground/my_ui.py

python3 tools/verify.py
python3 tools/deploy.py /run/media/USER/CARD --dry-run
python3 tools/deploy.py /run/media/USER/CARD
```

路径替换为实际挂载的 TF 根目录。也可手动复制 `sdcard/` 内部的 `playground/` 和 `playground_data/`，不要把整个 SDK 文件夹放到卡上。部署工具不删除文件，遇到不同内容默认拒绝覆盖；先备份，再根据需要使用 `--overwrite`。

连接电脑传文件时，在设备打开 **System → USB & Web → USB SD**；电脑复制完成后安全弹出，等设备显示 Off 并恢复本地挂载，进入 Playground 选中 `.py`，按左下 Run 或滚轮启动。应用复制到原始 TF 卡，不是 USB Key 的解密凭据卷。

```text
TF 卡根目录
├── playground/
│   └── my_counter.py                 菜单入口
└── playground_data/
    └── my_counter/                   应用自己的数据和辅助模块
```

修改后重复“复制 → 安全弹出 → 运行”，无需进入固件下载模式。菜单入口可分子目录，每层最多显示 24 个实际项目。入口是新全局字典中的 `exec`，不是新进程；已导入模块可能保留缓存，不能把重复运行当成全新 VM。多文件加载规则见[开发规范](DEVELOPMENT.md)。

## 5. 屏幕、按键和编码器 API 速查

| 能力 | 调用 | 用途 |
| --- | --- | --- |
| 创建会话 | `appui.open(title="", fps=15)` | 全屏前台画布；fps 范围 1～30，不保证实际达到该帧率 |
| 清屏与文字 | `ui.clear()`、`ui.text(x, y, text, size=10)` | 128×64、颜色 0/1；文字支持 ASCII 与换行 |
| 图形 | `ui.pixel(...)`、`ui.line(...)`、`ui.rect(..., fill=True)` | 点、线、空心或实心矩形 |
| 位图 | `ui.bitmap(x, y, w, h, data)` | MONO_HLSB，逐行、每字节 bit7 在左；可选透明色 |
| 刷新 | `ui.present()` | 提交快照；绘图后必须调用，不等待物理刷新完成 |
| 输入 | `ui.wait_event(50)` | `ENCODER`正值向上、负值向下选择菜单，按完整步数移动；另有`ENCODER_PRESS`、`F1/F2/F3`、`CLOSED` |
| 生命周期 | `ui.running()`、`ui.close()` | 检查页面控制权、幂等关闭；上下文可自动关闭 |
| 能力检测 | `appui.capabilities()` | 查询 API 版本、字体、帧率、事件容量等 |

支持字号为 10/12/15/17/24px。appui 文字不是系统账号页的中日文字库功能；不要假设 `ui.text()` 可以直接显示中文。底栏固定左 F3、中 F2、右 F1，通常为主动作、次动作、退出；编码器按下可兼容主动作。

绘图和输入必须在应用入口线程中使用。长按 F1 两秒可以撤销页面，不能强制结束卡死的 Python 或底层调用。完整错误、位图格式和事件规则见[appui API](APPUI.md)。

菜单索引从上到下递增，更新时使用`selected - value`并按列表边界处理；合并事件必须使用完整步数。上文计数器的`count + value`用于数值调整，不是菜单选择。完整规则见[滚轮与菜单索引](APPUI.md#滚轮与菜单索引)。

## 6. 外置 IO 与标准 MicroPython 接口

外部接口按 **3.3V 逻辑**使用，外设与设备共地。连接器针号与 GPIO 编号不同；接线前先找到实物 #1 标记，不依据本文推测连接器正反方向。

| 用途 | 连接器 / GPIO | 推荐接口与限制 |
| --- | --- | --- |
| 通用数字 IO | #14～#10 分别为 GPIO1～5 | `machine.Pin`；按外部电路选择输入、输出、上拉或开漏 |
| I²C | #9 SCL=37；#8 SDA=40，已上拉 | `machine.SoftI2C`，或显式硬件 `I2C(1)`；不使用系统 I2C0 |
| SPI | #5 SCK=36；#6 MISO=35；#7 MOSI=38 | `machine.SPI(1)`；从空闲 GPIO1～5 选 CS；不使用 TF 控制器 SPI(2) |
| UART | 例如 #14 TX=1、#13 RX=2 | `machine.UART(1)`；3.3V TTL，接对端 RX/TX；与 GPIO/CS 使用互斥 |
| PWM、计数等 | 从空闲外部信号脚选择 | 复用 `machine.PWM`、固件已有 `esp32` 等接口；先查控制器/定时器保留项 |
| 电源 | #2 为 3.3V 输出；#1 为 5V VBUS 输入/输出；#3/#4 为地 | 电源针不是信号针；额定电流和多电源并接条件待硬件确认 |

系统 OLED/RTC、TF、电池、白光 LED、USB 与按钮引脚不得直接重配。标准模块已存在也不代表资源空闲；`espctrl.resource_status()` 只列静态保留资源，不是申请锁。

### 数字输入

```python
from machine import Pin

signal = Pin(4, Pin.IN, Pin.PULL_UP)  # 外部 #11 / EX_IO4
try:
    level = signal.value()  # 可传给自己的结果页或appui页面
finally:
    signal.init(Pin.IN)     # 释放应用添加的上拉配置
```

### I²C 外设发现

下例只用于已确认允许地址探测的外设。`scan()` 找到地址不等于已经获得传感器数据；真实读取需遵循器件协议。

```python
from machine import Pin, SoftI2C

scl, sda = Pin(37), Pin(40)
try:
    bus = SoftI2C(scl=scl, sda=sda, freq=100_000, timeout=50_000)
    addresses = bus.scan()
finally:
    scl.init(Pin.IN)
    sda.init(Pin.IN)
```

外部 SPI 的模式、片选和事务清理使用[接线指南的完整示例](EXTERNAL_HARDWARE.md)。UART 可使用 `UART(1, baudrate=9600, tx=1, rx=2, timeout=50)` 等有界配置，完成后 `deinit()`；UART 是原始字节通道，协议解析、缓存和数据缺失由应用处理。这里的代码片段须嵌入应用，不是整机硬件验收程序。

### 不应照搬通用 ESP32 例程的地方

GPIO1～5 有 ADC1 功能，但本机电池测量已占用 ADC1 单元，当前不提供可直接并用的外部 ADC 共享接口；需要模拟采样可接外部数字总线 ADC。外部 14 针没有原生 DAC 输出，也不增加 DAC API。硬件 I²C 的 `deinit()` 在当前 ESP32 绑定中没有实际释放回调；要求短任务完全释放时优先使用上面的 SoftI2C 方式。PWM 还须避开白光 LED 的通道7/定时器3。详细说明以[外部硬件指南](EXTERNAL_HARDWARE.md)为准。

## 7. 做一张自己的表盘

选择 [clockface_demo.py](../examples/clockface_demo.py) 修改排版，保留 `API_VERSION = 1` 和 `update(ctx)`。使用 `ctx.clear()`、`ctx.text()`、`ctx.canvas` 绘图；外设访问使用表盘自己的 `ctx.gpio/i2c/spi/uart` 有限事务接口，不把 appui 循环嵌入表盘。

解锁后进入 **System → USB & Web → Web configuration**，验证 PIN，在网页“表盘”页选择 UTF-8 `.py`，按设备 F3 确认。退出管理，回到锁屏观察。源码最大 16KiB，一次安装一份；替换和删除都从网页操作，删除后恢复系统默认表盘。

表盘活动时每秒最多调用一次 `update(ctx)`，必须一秒内返回，不能自行决定系统休眠时间。首轮加载、编译、setup 和 update 共用预算。没有脚本或失败时回退默认；超时可能触发复位，上电按住 F3 可跳过故障脚本后再删除/替换。完整开发、传感器模板与省电边界见[表盘指南](CLOCKFACE.md)。

## 8. 调试、资源与分享

需要 traceback 时启用 **System → USB & Web → USB Serial**，连接设备新枚举的 CDC。`print()` 不自动显示在 OLED；默认串口关闭。切换串口或 USB 组合会影响当前连接。

程序与系统共享 VM/GIL，可信应用可以接触解锁后的数据，并非权限沙箱。交互程序运行时暂停后台 FIDO2；正常结束并清理后恢复。退出时关闭自己创建的外设、文件、socket、PWM 和任务；运行器恢复 GC 设置并安排回收，GC 不能替代硬件清理。

至少验证首次与重复运行、正常退出、无外设/通信超时、非法参数和失败后再次运行，记录实际固件、硬件连接与结果。耗时操作限制等待和内存；不要用计数器常量假装已有强制中断保障。

分享时附源码、部署结构、版本要求、操作说明、所需外设、清理方式、许可证和未测事项。现有作品见[应用展示目录](APP_SHOWCASE.md)。


## 9. 常见问题

| 现象 | 检查 |
| --- | --- |
| 菜单看不到文件 | 卡上 playground 路径、.py、隐藏项和每层数量限制 |
| 立即 Done | 是否调用 main；返回 False 不表示失败 |
| No module named appui | 固件是否启用appui；不要部署同名空实现 |
| UI unavailable | 首行标记、从 Playground 启动、在入口线程打开；不要从 REPL/子线程调用 |
| PY ERR | 串口 traceback、依赖/路径/资源和文本长度/ASCII 限制 |
| Running 不结束 | 无限循环或原生阻塞；常量预算和 UI 关闭不能强制停止 VM |
| OLED 无结果 | 有限任务是否在 Busy 内提交，后续异常是否清除；交互是否 present |
| TF 读写失败 | USB SD 是否已弹出且恢复 Off，应用目录是否存在 |
| 运行重启 | 固件版本、栈/堆和驱动；更新 SD 脚本不能扩大固件线程栈 |


有限任务可从 `examples/hello_results.py` 开始，在Busy中提交结果后返回；返回False不代表失败。文件头须写明依赖、最低固件、资源和停止方式。主机不提供真实apphw/appui，不能直接执行设备脚本；测试模拟不要部署到TF卡。
