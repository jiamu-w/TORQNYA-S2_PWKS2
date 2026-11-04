# appui 通用交互 SDK（API 1）

适用SDK v2.4.0 / PWKS2 v1.10.33，固件需启用appui。
文字使用ProFont，启动前可用capabilities()查询字体、字号和绘图能力。
本页为正式接口；[类型提示](../api/appui.pyi) 仅供编辑器，[完整示例](../examples/interactive_demo.py)
展示图形和输入。验证范围见 [记录](VALIDATION.md)，尚无本版实机性能验收。

## 启动与最小程序

第一行必须是标记，前面不放 shebang、编码声明或空行；保存到 /sd/playground/ 或分类子目录，
从设备 Playground 启动。不能从 REPL、普通脚本或子线程直接打开会话。

```python
# pwks2: appui
import appui

with appui.open("Example", fps=15) as ui:
    ui.clear()
    ui.text(0, 0, "HELLO", size=12)
    ui.present()
    while ui.running():
        event = ui.wait_event(50)
        if event and event[0] in ("F1", "CLOSED"):
            break
```

脚本在独立 16 KiB 栈应用线程中运行，与系统共享 VM/GIL。只允许一个前台程序和一个会话。
运行期间 **FIDO2 暂停并释放**；程序结束且 GUI 清理完成后，按原解锁/存储条件恢复，
USB 描述符和串口偏好不因 SDK 改变。没有标记的普通脚本使用同步Busy/结果页。

## 接口

| API | 返回与边界 |
| --- | --- |
| appui.open(title="", fps=15) | 创建全屏 128×64 Session，等 GUI 接管最多 1 秒。title 最多 32 字节，仅作预留标识，不绘制标题栏；fps 整数 1～30 |
| ui.close() | 幂等撤销页面，等 GUI 解绑最多 1 秒，超时抛 OSError；不终止脚本或释放其外设 |
| ui.running() | bool，当前线程/句柄是否仍有页面控制权；不代表程序是否结束 |
| ui.clear(color=0) | 填黑或白；所有颜色参数只能是 0/1 |
| ui.text(x, y, text, color=1, size=10) | ProFont 点阵 10/12/15/17/24 px；24 px 为离线派生字库，其他字号保留原始像素。坐标是行框左上角，最多 256 字节 ASCII/换行。不支持中文、字偶调整；按字形 advance 排列 |
| ui.pixel(x, y, color=1) | 绘制点，屏幕外裁剪 |
| ui.line(x0, y0, x1, y1, color=1) | 裁剪后绘制单像素线 |
| ui.rect(x, y, w, h, color=1, fill=False) | 矩形或填充；宽高非负，零尺寸不绘制 |
| ui.bitmap(x, y, w, h, data, transparent=None) | 绘制 1-bit 位图，格式见下文 |
| ui.present() | 返回会话内非零帧序号，复制当前快照并异步提交，让出调度；不等待物理 I²C 完成，未显示旧帧可被最新帧替换 |
| ui.wait_event(timeout_ms=50) | 位置参数，0 立即查询，1～60000 ms 等待，None 一直等待但仍检查关闭；超时返回 None |
| appui.capabilities() | 返回能力字典，字段见下表 |

只有 open/text/rect/bitmap 支持表中关键字参数，其他方法按位置传参。
坐标/矩形尺寸取值 −32768～32767，负宽高无效；绘图只改变本地缓冲，需要 present 才会显示。
所有会话操作在入口应用线程完成；跨线程会话操作被拒绝，running 返回 False。
关闭后的绘图/提交抛 OSError，close 可重复调用；不要吞掉异常后继续循环提交。

| 能力字段 | 当前值 |
| --- | --- |
| api_version / width / height | 1 / 128 / 64 |
| features | ("text", "pixel", "line", "rect", "bitmap") |
| font / font_sizes | "ProFont" / (10, 12, 15, 17, 24) |
| bitmap_format | "MONO_HLSB" |
| default_fps / max_fps | 15 / 30，刷新上限，不保证实际 FPS |
| event_capacity / escape_ms | 32 / 2000 |
| background_fido / force_stop_vm | False / False |

类型定义用 `Capabilities` 描述能力字典，用可区分事件元组描述滚轮、按键和关闭原因；
这些类型只供电脑编辑器使用，不要在设备端导入 typing 或复制 .pyi。
自动锁屏在整个 appui job 期间暂停，即使页面已关闭但程序尚未返回；
退出收尾后重新计时，文件列表中的普通停留仍会计时。

## 位图

唯一格式 MONO_HLSB：**逐行排列，每字节 bit7 对应最左像素**。
每行 ceil(width/8) 字节，行尾未用低位忽略；宽 1～128、高 1～64，
data 长度必须精确为 ceil(width/8) × height。8×8/16×16/32×32 分别占 8/32/128 字节。

```python
icon = bytes((0x3C, 0x42, 0x81, 0xA5, 0x81, 0x99, 0x42, 0x3C))
ui.bitmap(60, 20, 8, 8, icon, transparent=0)
ui.present()
```

transparent=None 黑白覆盖，0 黑色透明，1 白色透明。
源数据可为 bytes/bytearray/只读 buffer，立即绘入本地缓冲，GUI 不保留 Python 对象引用。

## 事件与退出

| 返回值 | 含义 |
| --- | --- |
| ("ENCODER", value) | 菜单中正值向上选上一项，负值向下选下一项；按完整步数移动 |
| ("ENCODER_PRESS", 0) | 滚轮按下 |
| ("F1", 0) / ("F2", 0) / ("F3", 0) | 消抖后的单次按下，不自动连发 |
| ("CLOSED", reason) | 系统/应用撤销；优先于旧输入，重复读取仍返回关闭 |
| None | 等待超时，不表示关闭 |

### 滚轮与菜单索引

| 滚轮事件值 | 菜单动作 |
| --- | --- |
| `value > 0` | 向上选择上一项 |
| `value < 0` | 向下选择下一项 |
| `abs(value) > 1` | 按实际步数连续移动，不能只按正负移动一项 |

列表索引从上到下递增，因此索引变化量为`-value`。例如`+3`向上移动三项，`-2`向下移动两项。
下面示例适用于非空、不循环的菜单；空列表应保持无选中项，不执行索引移动：

```python
if kind == "ENCODER" and item_count > 0:
    selected = max(0, min(item_count - 1, selected - value))
```

数值调节和图形移动由应用定义，不应把它们的增减公式直接用于菜单索引。

队列 32 项，仅合并相邻同向滚轮，换向/按键保留顺序；合并超出 int32 时保留独立事件。
容量不足不覆盖按键，而是撤销并返回 CLOSED/overflow。进入/退出等待按键释放，避免启动点击重放。
按键物理顺序 F3 左/F2 中/F1 右。底部必须在对应位置只显示动作名称，
不显示 `F1`、`F2`、`F3` 或编号前缀；没有动作的列留空。
统一使用 y=53～63、10px字体与三列对齐，完整规则及坐标见
[功能键提示显示](DEVELOPMENT.md#功能键提示显示)。SDK不自动生成这些提示，应用负责绘制与更新。
应用默认优先 **F3 确定/执行主动作、F1 退出、F2 次要动作**；
编码器按下可作为 F3 的同功能快捷键，同时保留 F3。
主页面短 F1 退出时显示 Exit；子页面返回或弹窗取消时显示 Back/Cancel。
事件循环先处理 CLOSED/F1，再处理确认等操作。完整约定见
[按键优先级](DEVELOPMENT.md#按键优先级)。SDK 只提供事件，短按业务由应用实现。

**长按 F1 两秒**是不能屏蔽的系统页面撤销；短 F1 仍先产生普通事件。
reason 可为 closed、locked、usb、overflow、escape、finished、shutdown、gui_error。
锁定、USB 重新配置/介质所有权变化、下载和固件退出会撤销页面；旧句柄不能影响新会话。

可以嵌套短暂 with Busy()，此时原 Running 显示、普通输入暂停且旧输入清空，退出后等待释放。
不要在 Busy 中等待按键；长按 F1 撤销仍有效。

## 生命周期与限制

用 with 和 try/finally 关闭页面、清理自己获取的资源，并让程序返回。
执行器对正常返回、Exception、SystemExit/KeyboardInterrupt 均做 finally 收尾，
即使没有 with 也会撤销页面；不能依赖 GC 释放硬件。原菜单对象、目录、焦点和滚动位置保留。

**撤销 UI 不等于强制终止 VM。** 死循环或原生阻塞未结束时仍保持 Busy，
菜单/存储移交/新应用/FIDO2 等待；异常撤销可显示 RESTART IF STUCK，必要时用户重启。
原生调用长期持有 GIL 也会阻塞 service worker。SDK 不是沙箱，不自动关闭应用 RF、文件、PWM、
定时器或子线程；不支持应用子线程持有资源超出主程序生命周期。

Python 不接触 LVGL 对象、OLED 驱动或系统帧缓冲。绘图、提交快照和 GUI 显示各约 1 KiB，
另有队列/对象和 16 KiB 线程栈；建议复用数据和位图，避免每帧创建大量字符串。
默认上限 15 FPS，系统仍以 33 ms 检查 OLED、400 kHz I²C 差量传输；30 FPS 只是参数上限。
实际帧率、延迟、堆/栈峰值、USB 恢复与长时稳定性需实机验收。
