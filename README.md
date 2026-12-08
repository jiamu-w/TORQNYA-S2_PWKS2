# PWKS2 / TORQNYA-S2

[简体中文](README.cn.md) | English | [Project website](https://torqnya-s2.libw.workers.dev/en/)

**Keep your accounts at hand. Build your own tools with Python.**

PWKS2 is a programmable pocket device combining local password management, TOTP,
FIDO2, USB keyboard input, and MicroPython. A 128×64 monochrome display, rotary
encoder, three function keys, built-in battery, and external interfaces support
everyday account operations, sensor dashboards, desktop controls, and laboratory
tools. Its USB product name is **TORQNYA-S2**.

**On compatible firmware, copy a Python file to the TF card and run your app
without recompiling or flashing firmware.**

Documentation baseline is **firmware v1.10.56 · SDK v2.4.0 · MicroPython v1.29.0**.

![Device interface overview](docs/images/overview-1.png)

Reading path: this introduction → [User manual](docs/user-manual.en.md) →
[Playground development guide](docs/playground-guide.en.md).

## Start here

| Goal | Documentation |
| --- | --- |
| Set up the device or update firmware | [Getting started](docs/getting-started.en.md) |
| Learn operations, settings, and troubleshooting | [Illustrated manual](docs/user-manual-illustrated.en.md) · [Full reference manual](docs/user-manual.en.md) |
| Check specifications and external pins | [Hardware specifications](docs/hardware-spec.en.md) |
| Develop an app with AI assistance | [Playground guide](docs/playground-guide.en.md) |
| Find display, input, network, and device APIs | [API reference](docs/api-reference.en.md) |
| Install the SDK and run Hello World | [SDK overview](sdk/README.en.md) |
| Choose an app or clock-face template | [Examples](examples/README.en.md) |
| Find schematics and mechanical files | [Hardware files](hardware/README.en.md) |
| Review changes or send feedback | [Changelog](CHANGELOG.en.md) · [Contributing](CONTRIBUTING.en.md) |

## Feature overview

| Feature | What it does | Availability |
| --- | --- | --- |
| Password | Organize accounts, passwords, TOTP, and notes; type login information on a computer | Built in |
| FIDO2 | Confirm website registration/login, select discoverable accounts, manage credential notes | Built in |
| Scripts | Type text files from the TF card as USB keyboard input for reusable text and commands | Built in |
| USB web management | Manage accounts, credentials, settings, clock faces, and backups in a browser | Built in |
| Encrypted backup | Export one file, protect it with eight words, and restore on another device | Built in |
| Playground | Run Python apps, draw interfaces, and respond to the encoder and keys | Built-in runtime with a separate SDK |
| Custom clock faces | Install, replace, and remove Python clocks with bounded peripheral reads | Built-in installer and SDK templates |
| Hardware experiments | GPIO, I²C, SPI, UART, sensors, and digital modules | Standard MicroPython APIs; external modules required |
| Everyday tools | Clock, white/OLED lights, time synchronization, display settings, low-voltage protection | Built in |
| Infrared and Wi-Fi tools | Appliance power control and one-shot Wi-Fi scans | Separate app source packages in Release assets |

## Accounts, passwords, and TOTP

Password organizes accounts into folders with usernames, passwords, linked TOTP,
and multiline notes. View and create accounts or generate random passwords on
the device. The web interface adds editing, current-folder search, moves,
renaming, and deletion. Device-generated passwords default to 20 characters,
with an adjustable length of 8–64.

When connected to a computer, select an account to type through USB keyboard HID.
The username is followed by Tab; passwords and TOTP codes are sent without Enter,
so you control submission. Hold the encoder to view account details and notes.
TOTP supports SHA1/SHA256/SHA512, 6/8 digits, and configurable periods; settings
must match the website and require the correct time. Select the appropriate
keyboard layout in settings. Displayed characters and HID typing support have
different limits, detailed in the user manual.

![Account and verification code](docs/images/account-detail.png)

## FIDO2 website authentication

Once unlocked with secure storage ready, FIDO2 handles computer requests in the
background. The device displays the operation, website identifier, and account
for registration or login. Confirm or cancel with a physical key, and use the
encoder when choosing among discoverable accounts. The web interface lists
credential summaries and lets you edit local notes or delete credentials.

The implementation supports FIDO2 with capacity for up to 500 credentials;
legacy U2F/CTAP1 is not supported. Check compatibility with your actual website,
browser, and operating system; no certification or universal compatibility is
claimed. See the [user manual](docs/user-manual.en.md#6-fido2-authentication) for
PIN and login-confirmation policies.

![FIDO2 registration confirmation](docs/images/fido-register.png)

## USB text scripts and disk access

Scripts reads text files from the TF card's `scripts/` directory and types their
contents into the focused computer input. Reuse common text or commands this way;
file contents are sent as text. Python programs run through Playground.

System settings provide HID keyboard, USB Serial, USB SD, and USB Key switches.
USB SD exposes the raw TF card for copying apps and data; USB Key exposes the
decrypted secure volume. Local access to the relevant medium pauses during
export and resumes after safe ejection. For firmware installation, select
**System → Device → USB FW Update** to enter ROM download mode. For v1.10.55, see the [dedicated upgrade steps](docs/getting-started.en.md#upgrading-from-v11055-to-v11056) first.

## Browser management and encrypted backups

Connect directly by USB and verify the device PIN to enter web management.
Use the displayed address, normally `http://192.168.7.1/`. The interface supports
Chinese and English and brings these operations together:

- Account and folder management, TOTP configuration, and notes.
- FIDO2 credential summaries, local notes, and deletion.
- OLED brightness, display time zone, computer time sync, boot PIN entry, and FIDO login policy.
- Up to 24 time-sync Wi-Fi networks and an NTP host.
- Custom clock installation, replacement, and removal.
- Unified encrypted backup and overwrite restore with stages, progress, and elapsed time.

Sensitive viewing, writes, deletion, and backup/restore operations require
physical confirmation. Sessions expire after 15 minutes without web user activity.
Management uses USB-connected HTTP and is intended for a trusted computer; it
pauses FIDO2, ordinary typing, disks, and serial, and turns Wi-Fi off.

A backup combines accounts, account-linked TOTP, FIDO2 credentials, and notes
into one encrypted file with a device-generated eight-word passphrase. Keep the
file and passphrase to restore on another device. Restore overwrites the target's
corresponding credential data while retaining its device keys, PIN, Wi-Fi, and system
settings. Unlinked TOTP, apps, and clock faces are outside the backup scope.

![Web backup and restore](docs/images/web-backup-en.png)

## Extend the device with Python and AI assistance

Ordinary apps live in the TF card's `playground/` directory; application data can
use `playground_data/<app_id>/`. Edit a `.py` file, run host checks, copy it, and
launch it from the device menu. Transfer through a card reader or USB SD.
Everyday app development does not require the ESP-IDF toolchain.

The dedicated `appui` API provides text, pixels, lines, rectangles, bitmaps,
frame submission, F1/F2/F3 events, and encoder rotation/press events. Finite tasks
can use system result lists; interactive apps manage their own pages for counters,
sensor dashboards, and simple game development.

**AI-assisted workflow: describe a requirement → provide SDK docs and examples →
generate Python → check → copy → test on the device and iterate.** AI helps on the
computer; the resulting app does not require an online AI service to run. Type
hints, API contracts, examples, and verification/deployment tools give developers
and AI assistants an explicit interface reference.

![Python drawing and input](docs/images/appui-demo.png)

## Custom lock-screen clock faces

Install one UTF-8 Python clock face, up to 16 KiB, through web management. It lives
in a separate 64 KiB Flash partition. Add, replace, or delete it; the default clock
appears when no usable script is installed or execution fails. Clock faces can
display time, battery state, and external sensor data, and receive encoder
rotation and press events.

The system calls `update(ctx)` at most once per second; all sensor operations and
drawing must finish within one second. F3 opens system PIN entry, where F1 returns
to the clock. Clock scripts run before unlocking and must be trusted. See the
[clock-face API](sdk/docs/CLOCKFACE.md), currently documented in Chinese.

## External hardware and experiment apps

The 14-pin connector provides GPIO1–5, I²C (SCL37/SDA40), SPI
(SCK36/MISO35/MOSI38), 3.3 V output, 5 V VBUS input/output, and ground. UART can
use suitable free GPIOs. Standard MicroPython `machine` interfaces connect sensors,
displays, and other digital modules. GPIO logic is 3.3 V. Observe the system
battery ADC, OLED/RTC, and TF resource restrictions in the
[external hardware contract](sdk/docs/EXTERNAL_HARDWARE.md).

| App or example | Available material |
| --- | --- |
| Hello World and interactive drawing | SDK examples for text, graphics, keys, and encoder |
| Results and diagnostics | SDK examples for finite-task results, firmware, and static resource information |
| GPIO/I²C/SPI/UART clocks | SDK templates requiring actual peripheral wiring and protocol configuration |
| Wi-Fi scanner | Separate app source package; one scan followed by hotspot lists and details |
| Infrared appliance power | Separate app source package; 14 entry points, 13 appliance categories, 836 power codes; verify actual appliance compatibility |
| 802.11 frame experiments | SDK example; offline construction by default, transmission constrained by firmware and driver |
| Games | Can be developed with drawing/input APIs; no specific game is included in the current release materials |

Copy selected SDK examples, or install Wi-Fi/infrared apps from separate Release
attachments. Availability does not imply preinstallation on a shipped TF card.
The [example index](examples/README.en.md) links the basic sources.

## Pocket hardware and system settings

| Item | Current specification or function |
| --- | --- |
| Processor/runtime | ESP32-S2, 4 MB Flash, MicroPython v1.29.0 |
| Display/input | 128×64 monochrome OLED; pushable encoder; left F3, center F2, right F1 |
| Battery/charging | Built-in 200 mAh lithium-ion battery; 500 mA charging current |
| Physical switch | Controls battery power; does not disconnect USB power |
| Storage | TF/microSD; 64 MiB encrypted secure volume; separate 64 KiB clock-face partition |
| Everyday display | RTC clock, white LED light, OLED light |
| Time settings | Manual/computer time setting, Wi-Fi NTP sync, display time zone |
| Security/display | PIN, boot entry mode, automatic lock, FIDO login policy, OLED brightness |
| Low voltage | Repeated low readings while not charging trigger a warning, display/LED shutdown, and deep sleep; charging detection permits low-voltage operation |

OLED hardware brightness starts at 1%: 1% steps through 10%, then 5% steps up to
100%. Runtime depends on the display, USB, Wi-Fi, LED, and peripherals; no rated
battery runtime is provided. See [hardware specifications](docs/hardware-spec.en.md)
for power, electrical conditions, and pin details.

## Data protection and execution environment

Credentials reside in an encrypted secure volume on the TF card. Native
credentials are tied to device keys and managed through PIN and confirmation
flows. Use unified encrypted backup for migration; copying `key.img` alone does
not make it decryptable on another device.

Python apps share the system VM and filesystem and must be trusted. Interactive
apps pause background FIDO2. Use bounded timeouts and release peripherals, files,
and UI sessions. The [user manual](docs/user-manual.en.md) covers operations,
known limits, and recovery.

## Download and get started

GitHub Release attachments provide firmware, Windows/Linux/macOS flashing tools,
the SDK, standalone apps, and presentation images. Start with
[getting started](docs/getting-started.en.md), then the [SDK](sdk/README.en.md) and
Hello World. This repository includes SDK sources, references, basic examples,
and documentation; main firmware implementation sources remain private.

## License

**The firmware remains proprietary. The project-owned SDK may be used royalty-free
to develop commercial or noncommercial apps, including closed-source apps.**
You may modify the SDK and distribute necessary portions with your apps, subject to
the [license](LICENSE.en.md). Independent redistribution as an SDK product requires
separate permission. Third-party materials retain their own licenses.

## Images and hardware files

[Interface images](docs/images/README.en.md) are actual LVGL/browser renders with
synthetic data, not product photographs. The [schematics](hardware/schematics/README.en.md)
and [3D models](hardware/3d-models/README.en.md) directories contain a schematic PDF and mechanical STL files.
