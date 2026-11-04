# espctrl API 2：PWKS2专用接口

SDK v2.4.0 / 固件v1.10.33，MicroPython v1.29.0 / ESP-IDF v5.5.2。
模块API_VERSION为2。使用前检查模块是否编入固件；缺少模块时import抛ImportError。

## 原生接口选择

| 任务 | 接口 |
| --- | --- |
| Python堆 | `gc.mem_free()`、`gc.mem_alloc()` |
| IDF堆区域 | `esp32.idf_heap_info(capabilities)`；统计不是物理PSRAM容量测量 |
| 复位原因 | `machine.reset_cause()`，返回MicroPython归并后的复位类别 |
| Wi-Fi状态、信道、RSSI | `network.WLAN.active/isconnected/status/config`；构造WLAN可能初始化驱动 |
| CPU频率、Flash大小 | `machine.freq()`、`esp.flash_size()` |
| Python、IDF与板型信息 | `sys.implementation`、`os.uname()` |
| 可用模块和方法 | `import`、`hasattr` |
| PWKS2应用版本与构建标记 | `espctrl.firmware_info()` |

具体参数见MicroPython v1.29.0文档和本固件能力检测结果。

## 接口

| 接口 | 目的 |
| --- | --- |
| capabilities() | 本扩展API版本、已实现函数及raw TX标记；不返回上游功能副本 |
| firmware_info() | PWKS2应用版本、构建标记、编译Root配置 |
| resource_status() | PWKS2板级资源保留、既有安全/Busy/存储状态；不是运行时资源申请表 |
| esp_wifi_80211_tx(ifx, frame, en_sys_seq=True) | IDF原始单帧发送；见[802.11实验API](WIFI_RAW_TX.md) |

[五种帧构造器](WIFI_RAW_TX.md#帧构造器)由wifi_frames提供。
WLAN自动发送Beacon或扫描中的Probe不等于可自定义字节的帧构造/发送接口。

## 权限与副作用

capabilities()只报告扩展本身的编译能力，锁定/下载时也可调用。
firmware_info()、resource_status()和原始发送均要求本机已解锁且未进入下载流程，
否则OSError(13)，即EACCES。元数据/状态可在Busy或USB存储导出时只读查询，
不访问TF、凭据、NVS或密钥，不初始化Wi-Fi或其他驱动。
原始发送具有RF副作用，显式单帧调用和驱动边界见专项文档。

查询返回每次新分配的Python对象，修改结果不会改变固件状态；不主动调用gc.collect()，
分配仍可能触发自动GC，没有close资源。
查询不是跨任务原子快照，也不构成对raw machine/esp32接口的权限沙箱。
资源占用与外设释放由应用负责，系统保留资源不能重新配置。

## capabilities

```python
import espctrl
assert espctrl.API_VERSION == 2
caps = espctrl.capabilities()
```

| 字段 | 类型 / 含义 |
| --- | --- |
| api_version | int，2，与模块常量API_VERSION一致 |
| features | tuple[str, ...]，firmware_info/resource_status/esp_wifi_80211_tx |
| resource_claims | False，没有资源申请或自动回收 |
| wifi_raw_tx | True，提供原版IDF单帧发送封装，不表示RF已初始化或任意类型均可发送 |

上游功能检测例如：`import esp32; hasattr(esp32, 'PCNT')`，
CSI可检查 `hasattr(network.WLAN, 'csi_enable')`，不必构造WLAN对象。
CSI是否可用取决于固件编译配置。

## firmware_info

返回三个PWKS2专用字段：

| 字段 | 类型 / 含义 |
| --- | --- |
| firmware | str，应用版本，来自与Python应用版本相同的源码定义 |
| build_id | str，CMake配置时Git describe；已跟踪文件有未提交修改时含dirty；无Git时source-archive |
| test_root | bool，编译时是否使用公开测试Root，不包含Root/PIN值 |

build_id是源码标记，不是镜像唯一校验值，不同未提交内容可能同名；交付另记录SHA256。
通用诊断使用上表中的MicroPython接口。

## resource_status

| 字段 | 类型 / 含义 |
| --- | --- |
| ownership_tracking | False，未建立运行时所有权表 |
| unlocked / download_active / busy | bool，PWKS2当前状态，非跨任务原子快照 |
| storage_state | 0本地、1导出、2主机已弹出待回收；沿用apphw语义 |
| system_reserved_gpio | tuple[int, ...]，OLED/RTC、TF、输入、电池/充电、LED与USB引脚 |
| external_gpio | tuple[int, ...]，外部1～5、36/35/38、37/40；芯片GPIO编号 |
| external_state | unmanaged_unknown，不表示空闲 |
| ir_gpio | 16，板载红外LED编号；调用见[红外LED](FIRMWARE_API.md#红外-led)，字段不提供资源锁或自动清理 |
| reserved_ledc | (7, 3)，系统LED通道/定时器 |
| controllers | i2c0/spi3/adc1为system_reserved，spi2/i2c1/pcnt为unmanaged_unknown |

即使TF未挂载也不会把保留控制器标为可抢占；GPIO15不是已确认的外部排针。
直接创建的machine/esp32对象不登记于此表，不应用该接口推断任意硬件可安全重配。

## 直接使用已有MicroPython功能

```python
import gc
import esp
import esp32
import machine
import os
import sys

python_free = gc.mem_free()
python_used = gc.mem_alloc()
heaps = esp32.idf_heap_info(esp32.HEAP_DATA)
cpu_hz = machine.freq()
flash_bytes = esp.flash_size()
reset_cause = machine.reset_cause()
platform = os.uname()
python_version = sys.implementation.version
```

idf_heap_info返回区域列表，每个为(total, free, largest_free, minimum_free)。
本IDF的内部DMA堆可使用 `(1 << 11) | (1 << 3) | (1 << 2)` 作为capabilities；
SPIRAM/8BIT为 `(1 << 10) | (1 << 2)`。这些是IDF能力掩码，不是espctrl常量。
不同能力集合可能重叠，不能直接相加；PSRAM区域总量不等于物理PSRAM芯片容量。

## 错误与验证

三个无参数查询接受额外参数时抛TypeError；分配失败抛MemoryError。
原始发送参数、OSError驱动码和缓冲区合同见专项文档。
[元数据示例](../examples/espctrl_diagnostics.py)展示firmware_info/resource_status和gc查询。
原生检查覆盖权限、返回值隔离、100轮GC查询和SDK示例；
原始TX及构造器分别测试，主机模拟不能替代设备端验证。
