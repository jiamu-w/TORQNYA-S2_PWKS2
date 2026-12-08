# 外部 14 针接口开发指南

板载红外LED为GPIO16，白光LED为GPIO17，均不属于本页的EX_IO扩展引脚。
调用方式、参数和清理示例见[红外LED](FIRMWARE_API.md#红外-led)与[白光LED](FIRMWARE_API.md#白光-led)。

适用：PWKS2 / TORQNYA S2 / ESP32-S2，固件v1.10.54、MicroPython v1.29.0；文档核对2026-11-06。
接口编号、信号名、供电方向及 I2C 已上拉的信息来自硬件维护者提供的定义；
#1 已确认是 **5V VBUS 输入/输出**。芯片功能按下列 Espressif 官方资料核对。
软件资源状态来自当前实现的只读核对，接线与电气条件须按实际硬件验证。

## 针脚定义

`#n` 是连接器针号，`GPIOn` 是 ESP32-S2 芯片编号，`ADC1_CHn` 是 ADC 通道号，三者不能混用。
下表沿用硬件定义的 #14 → #1 顺序；双排排列见下图。
**本图按用户正常使用、将设备拿正时的视角绘制，图中上下左右与实物一致，#1 位于右下角。**

![TORQNYA S2 EX_IO 2×7 外部接口针脚图](images/torqnya-s2-ex-io-pinout.png)

图示规格为 **2×7、2.54mm**。按上述用户视角，上排从左到右为 `14、12、10、8、6、4、2`，下排为 `13、11、9、7、5、3、1`；#1 位于图中右下角。图中的 IO1～5 对应 EX_IO1～5，不是连接器 #1～#5。

接线时同时遵守以下条件：

- 所有信号脚使用 **3.3V 逻辑**；#1 是 **5V VBUS 输入/输出**，#2 是 **3.3V 输出**。供电电流和多个电源并接条件仍须按板级电路确认。
- `ADC1_CH0～4` 是芯片复用能力；**当前固件 ADC1 被电池测量占用，不能直接用这些标记认定外部 ADC 可用**。本图不改变 ADC 使用限制。
- `PU` 表示 I²C 已有上拉，阻值和上拉电源仍待板级确认；`RTC1～5` 是 `RTC_GPIO1～5`，不是独立 RTC 外设；`TOUCH1～5` 是触摸通道。
- 图中 SPI 方向以设备作为主机为准；连接器没有专用 CS，可从空闲 EX_IO 中选择。UART 可复用空闲 GPIO，不占用固定的专用针脚。

原图由维护者于2026-11-06提供，原文件名为 `TORQNYA S2 EX_IO Pinout Guide.png`，分辨率2172×724。此处保留原始像素与文字，电气条件和软件使用限制由本页补充。

| 针号 | 信号名 | 连接 / 方向 | 固定模拟功能及说明 |
| --- | --- | --- | --- |
| #14 | EX_IO1 | GPIO1，输入/输出 | ADC1_CH0、TOUCH1、RTC_GPIO1；无 DAC |
| #13 | EX_IO2 | GPIO2，输入/输出 | ADC1_CH1、TOUCH2、RTC_GPIO2；无 DAC |
| #12 | EX_IO3 | GPIO3，输入/输出 | ADC1_CH2、TOUCH3、RTC_GPIO3；无 DAC |
| #11 | EX_IO4 | GPIO4，输入/输出 | ADC1_CH3、TOUCH4、RTC_GPIO4；无 DAC |
| #10 | EX_IO5 | GPIO5，输入/输出 | ADC1_CH4、TOUCH5、RTC_GPIO5；无 DAC |
| #9 | EX_I2C_CLK | GPIO37，已上拉 | 外部 SCL；无 ADC、DAC、触摸或 RTC GPIO 功能 |
| #8 | EX_I2C_DAT | GPIO40，已上拉 | 外部 SDA；也复用 JTAG MTDO；无模拟/RTC GPIO 功能 |
| #7 | EX_SPI_MOSI | GPIO38，输入/输出 | 约定为主机数据输出；无模拟/RTC GPIO 功能 |
| #6 | EX_SPI_MISO | GPIO35，输入/输出 | 约定为主机数据输入；无模拟/RTC GPIO 功能 |
| #5 | EX_SPI_CLK | GPIO36，输入/输出 | 约定为主机时钟；无模拟/RTC GPIO 功能 |
| #4 | GND | 电源地 | 与外设共地 |
| #3 | GND | 电源地 | 与外设共地 |
| #2 | EX_+3.3V | 3.3V 输出 | 供电端，不是 GPIO 或 ADC 输入 |
| #1 | 5V_VBUS | 5V 输入/输出 | 供电端，不是 GPIO；不是 3.3V 信号 |

GPIO1～5 的 ADC/RTC 映射及 GPIO40 的 JTAG 功能见
[ESP-IDF GPIO 表](https://docs.espressif.com/projects/esp-idf/en/v5.5.2/esp32s2/api-reference/peripherals/gpio.html)；
触摸及其余引脚复用见 [ESP32-S2 数据手册 v1.9，第 2 章](https://documentation.espressif.com/esp32-s2_datasheet_en.html)。
GPIO35～40 在 ESP32-S2 上可作数字输入/输出，不能套用经典 ESP32 的 GPIO34～39 仅输入规则。

## 电气与供电

整机硬件补充（维护者于 2026-10-29 确认）：内置 **200mAh 锂离子电池**，充电电流 **500mA**；物理电源开关**不会关闭 USB 供电**，所以连接 USB 时不能以开关 OFF 判断整机或外部电源针已断电。500mA 相当于该电池容量的约 2.5C，须按实际电芯规格核对允许充电倍率；本文没有由此推算充满时间、续航或外部供电额定电流。

外部信号按 **3.3V 逻辑**设计。5V VBUS 的存在不代表 GPIO 耐受 5V；
5V 逻辑外设须使用合适的电平转换，模拟输入另行分压/保护。
数据手册第 5.4 节给出的高电平输入上界为所属电源域 VDD + 0.3V，
不是允许把 GPIO 作为 5V 信号输入的依据。

#2 只记录为 3.3V 输出，#1 只记录为 5V 输入/输出。接口定义未给出最大供电电流、
稳压器余量、限流、反向阻断或 USB 同时供电的电源路径；不能把芯片 GPIO 驱动电流
当作连接器供电能力，也不能据此承诺 USB 接电脑时可并接另一个 5V 电源。
这些板级参数须依据原理图/实测补齐；电机、继电器等负载使用独立驱动及合适电源。

#8/#9 已上拉，但未提供阻值及上拉电源，连接外设前确认总线高电平为 3.3V。
外设模块自带的上拉会与板上电阻并联；尤其不能由模块把总线上拉到 5V。
I2C 是开漏总线，频率与上拉、电容和连线有关，先用 100kHz；ESP32-S2 支持至 400kHz。
依据：[ESP-IDF I2C 电气与频率说明](https://docs.espressif.com/projects/esp-idf/en/v5.5/esp32s2/api-reference/peripherals/i2c.html)。

## AD：模拟输入

**芯片上可用五路 ADC1 输入，但当前固件没有开放外部 ADC 的共享接口。**
GPIO1～5 的通道依次为 ADC1_CH0～4；ADC 是固定引脚功能，不能经 GPIO Matrix 搬到 GPIO35～40。

当前电池驱动已为 GPIO10 / ADC1_CH9 创建 ADC1 oneshot 句柄。
MicroPython `machine.ADC(Pin(1))` 或通过 `ADCBlock` 连接该引脚时，会尝试另建同一个 ADC1 单元，
在正常电池初始化成功后发生占用冲突；不能把两者当成相互独立的 ADC。
ESP-IDF 对已注册单元返回 `ESP_ERR_NOT_FOUND`，MicroPython 将错误上抛。
这是依据源码及 IDF 分配契约作出的判断，不是本次实机采样结果。
不能通过销毁系统 ADC、停止电池任务或绕过锁来解决。
依据：[ADC 单元分配及硬件限制](https://docs.espressif.com/projects/esp-idf/en/v5.5/esp32s2/api-reference/peripherals/adc_oneshot.html)。

需要模拟采样时可使用外部I²C/SPI ADC。模拟输入的量程、精度和校准由外部器件规格与接线决定；不能通过销毁系统ADC或停止电池任务获得采样权限。

## DA：模拟输出

**这 14 针没有原生 DAC 输出。** ESP32-S2 的两个 8-bit DAC 固定在 GPIO17/18，
本板分别用于白光 LED 和 TF MOSI，均未引到此连接器，不能经 GPIO Matrix 改到 EX_IO1～5。
不要套用经典 ESP32 的 DAC GPIO25/26 示例。
需要模拟输出时可接外部 I2C/SPI DAC；PWM 经外部低通滤波可产生平均电压，
但纹波、带宽、负载及精度由电路决定，不等同于原生 DAC。
依据：[ESP-IDF ESP32-S2 DAC](https://docs.espressif.com/projects/esp-idf/en/v5.5/esp32s2/api-reference/peripherals/dac.html)。

## 数字复用与控制器选择

这些信号 GPIO 均可作数字输入/输出、边沿中断或开漏；UART、I2C、SPI、LEDC PWM、
RMT 等数字信号可按外设方向要求经 GPIO Matrix 路由。
引脚上的 SPI/I2C 名称是板级用途约定，不表示芯片只能在这些引脚使用相应总线。
复用同一引脚前须释放原功能；GPIO40 作 SDA 时不能同时作 JTAG MTDO。
GPIO35～37 还涉及芯片的存储总线复用，其他板型/Flash/PSRAM 配置须重新核对占用。
芯片有某外设并不代表当前 MicroPython 或 apphw 已开放相应 API。

| 用途 | 当前开发约定 |
| --- | --- |
| SPI 主机 | 外部选 `machine.SPI(1)`（IDF SPI2），显式指定 SCK=36、MOSI=38、MISO=35；TF 的 `SDCard(slot=2)` 占用 IDF SPI3，即 `machine.SPI(2)`，不可重配 |
| SPI 片选 | 连接器未给专用 CS；从空闲 EX_IO1～5 选择，例如 EX_IO1 / GPIO1 / #14，应用自己拉低/拉高 |
| I2C 主机 | 外部 SCL=37、SDA=40；系统 I2C0 在 GPIO6/8 供 OLED/RTC 使用，不可重配；硬件总线选 `I2C(1)`，也可用 `SoftI2C` |
| UART | 可选空闲信号 GPIO，例如 TX=1、RX=2，用 `UART(1, ..., tx=1, rx=2)`；仅 3.3V TTL，RS-232/RS-485 须外接收发器；不改系统 UART0 |
| PWM | 用 `machine.PWM`；系统保留 LEDC 通道7/定时器3，用户剩7通道/3个频率定时器，共享频率有资源约束；退出 `deinit()` |
| 电容触摸 | GPIO1～5 支持 `machine.TouchPad(Pin(n))`；S2 触摸时读数通常增大，需按电极、连线和环境标定；同一引脚不能同时采 ADC/驱动输出 |
| 低功耗/唤醒 | GPIO1～5 有 RTC GPIO 能力；这是芯片能力，不授予 Playground 接管系统睡眠或改写锁屏唤醒配置的权限 |

SPI 控制器映射已核对基线的 `ports/esp32/machine_hw_spi.c` 和 `machine_sdcard.c`，
不能把 `SDCard(slot=2)` 的 slot 数字直接当成 ESP-IDF SPI2。
总线时序依据：[ESP-IDF SPI Master](https://docs.espressif.com/projects/esp-idf/en/v5.5.2/esp32s2/api-reference/peripherals/spi_master.html)。
触摸 API 与变化方向见 [MicroPython v1.29.0 TouchPad](https://docs.micropython.org/en/v1.29.0/esp32/quickref.html#capacitive-touch)。

## 最小初始化示例

以下为连接完成后嵌入应用的片段，不是自动运行的硬件验收脚本。
遵循 [资源所有权与异常清理](DEVELOPMENT.md#5-所有权与异常清理)，同一外设只由一个程序管理。

外部 SPI：根据实际外设填写协议和 SPI 模式，初始 1MHz 不代表已验收的最高频率。

```python
from machine import Pin, SPI

cs = Pin(1, Pin.OUT, value=1)  # #14 EX_IO1，示例用作低有效 CS
spi = None
try:
    spi = SPI(1, baudrate=1_000_000, polarity=0, phase=0,
              sck=Pin(36), mosi=Pin(38), miso=Pin(35))
    # 在此按外设协议操作；每次事务 finally: cs(1)
finally:
    try:
        cs(1)
        if spi is not None:
            spi.deinit()
    finally:
        cs.init(Pin.IN)  # 外设需要在应用退出后保持不选中时，应有硬件 CS 上拉
```

外部 I2C：短任务可用 SoftI2C，不占用硬件控制器，退出后将两线恢复为输入释放总线。
仅对已确认允许地址探测的外设使用 `scan()`。

```python
from machine import Pin, SoftI2C

scl, sda = Pin(37), Pin(40)
try:
    i2c = SoftI2C(scl=scl, sda=sda, freq=100_000, timeout=50_000)
    addresses = i2c.scan()
finally:
    scl.init(Pin.IN)
    sda.init(Pin.IN)
```

需要硬件 I2C 时显式用 `I2C(1, scl=Pin(37), sda=Pin(40), freq=100_000)`；
当前基线 I2C 对象虽有公共 `deinit()`，ESP32 绑定未提供对应释放回调，调用不会释放硬件总线；
不能照搬 SPI 的释放方式或依赖 GC 回收控制器。
采用硬件 I2C 的应用须约定同一端口的复用与生命周期；要求任务结束完整释放外设时使用上例。
`TouchPad` 同样没有公开 `deinit()`，不要虚构释放调用。

## 来源与验收边界

- 连接器：硬件维护者于2026-10-26提供并修正的针脚定义，以及2026-11-06提供并确认采用设备拿正时用户视角的上述双排说明图；上拉阻值及额定电流仍待确认。
- 芯片：Espressif ESP32-S2 数据手册 v1.9，重点为第 2 章引脚、4.2 节外设、5.4/5.5 节电气/ADC；链接见上文。
- 驱动：ESP-IDF 5.5 系列官方文档及本项目固定的 v5.5.2 源码；MicroPython 使用项目固定的 v1.29.0。
- 固件资源：`board_config.h`、`battery.c`、`i2c_bus.c`，以及 MicroPython SPI/SD/ADC/I2C 绑定；独立包使用者不需要主仓库即可阅读本文。

本次检查仅覆盖针脚与源码/官方资料对应、文档链接及独立包内容。
实际连接器方向、供电/回灌路径、I2C 上拉、SPI 时序、触摸基线需单独实测。
