# Getting started

[简体中文](getting-started.md) | English

For PWKS2 / ESP32-S2, firmware v1.10.56. USB product name: TORQNYA-S2.

[Illustrated manual](user-manual-illustrated.en.md) · [Full reference manual](user-manual.en.md)

## 1. Start and unlock

Normal startup shows the full-screen cat animation, followed by the lock-screen
clock. Press the lower-left **F3** key to enter the PIN screen; the lower-right
**F1** key returns to the clock. A newly initialized device uses PIN `1234`.
An existing device keeps its own PIN.

The physical keys are **F3, F2, F1 from left to right**. Action labels in the bottom
bar correspond to the keys directly below them.

![Lock-screen clock](images/clock.png)

For first-time secure storage setup, insert a suitable TF/microSD card, unlock the
device, and select **System → Storage → Create secure storage** to create the
64 MiB `key.img` container. Keep power connected during creation and writes.
The device checks an existing image each time you unlock. If it shows `Key image cannot open`, choose **Keep** to preserve it or **Rebuild** to confirm creation of an empty volume. Rebuilding requires an additional 64 MiB of free space. Restore credentials from a previously exported encrypted backup. Check `Init K …%` on the OLED for creation progress.
Change the PIN at **System → Security → Change PIN**. Set the correct time before
using TOTP.

## 2. Update firmware

Download the matching firmware ZIP and the official esptool archive for your
computer from GitHub Releases. Before upgrading, export an encrypted backup from
the web interface and save its eight-word passphrase separately.

Safely eject any device disk mounted by your computer, then select
**System → Device → USB FW Update**. Confirm the newly enumerated ROM download
serial port. For v1.10.55, follow the [dedicated upgrade steps](#upgrading-from-v11055-to-v11056) below. For other supported versions, extract the firmware ZIP and follow its README:

```sh
python3 flash.py --check
bash flash.sh --port /dev/ttyACM0
```

On Windows, use `flash.cmd --port COM7`. Substitute your actual port.
The default command updates only the application. For a first installation or
an incompatible old partition layout, follow the firmware guide's `--full`
instructions. These images support the current PWKS2 ESP32-S2 hardware only.

### Upgrading from v1.10.55 to v1.10.56

1. Unlock once with the correct PIN on the old firmware to clear the failure count. Save a unified encrypted backup and its eight-word passphrase. The count survives the upgrade, and a count of nine or more triggers key erasure on the first boot of the new firmware.
2. Use the dedicated PIN journal upgrader supplied by the maintainer. Start with its read-only `--check` to verify the layout and planned writes. This version adds a PIN journal partition. The generic application update and `--full` paths cannot identify or migrate old LittleFS data in that area.
3. If the device already displays `PIN GUARD DATA ERROR`, preserve its flash and TF card data and use the same dedicated tool to check it. After unlocking, check that your accounts and FIDO2 credentials still work.

## 3. Run Hello World

From this repository's root directory:

```sh
cp sdk/examples/hello_world.py sdk/sdcard/playground/hello_world.py
python3 sdk/tools/verify.py
python3 sdk/tools/deploy.py /run/media/USER/CARD --dry-run
python3 sdk/tools/deploy.py /run/media/USER/CARD
```

Replace the path with the root of the mounted raw TF card. Alternatively, copy the
single example manually into the card's `playground/` directory. After a USB SD
transfer, safely eject the disk and wait for the device to remount it locally.
Open Playground and run Hello World; press F1 to exit.

Do not deploy to USB Key. API reference files, host tools, and the entire SDK
directory do not belong in the device's application directory.

## 4. Web management and backups

Select **System → USB & Web → Web configuration** to open USB-connected web
management. Use the address displayed on the device. Manage accounts, FIDO notes,
Wi-Fi settings, custom clock faces, and encrypted backups there.

The session expires after 15 minutes without user activity in the web page;
background polling does not extend it. Export generates an eight-word passphrase.
Restore requires that passphrase and overwrites the target device's associated
credential data. Keep a backup of the target's existing data before restoring.

![Web backup interface, Chinese UI](images/web-backup-zh.png)

Next: [Playground guide](playground-guide.en.md), [API reference](api-reference.en.md),
or [hardware specifications](hardware-spec.en.md).
