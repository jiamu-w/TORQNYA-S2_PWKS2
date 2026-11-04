# Getting started

[简体中文](getting-started.md) | English

For PWKS2 / ESP32-S2, firmware v1.10.45. USB product name: TORQNYA-S2.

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
An existing valid container does not need to be recreated.
Change the PIN at **System → Security → Change PIN**. Set the correct time before
using TOTP.

## 2. Update firmware

Download the matching firmware ZIP and the official esptool archive for your
computer from GitHub Releases. Before upgrading, export an encrypted backup from
the web interface and save its eight-word passphrase separately.

Safely eject any device disk mounted by your computer, then select
**System → USB & Web → USB FW Update**. Confirm the newly enumerated ROM download
serial port. Extract the firmware ZIP and follow its README:

```sh
python3 flash.py --check
bash flash.sh --port /dev/ttyACM0
```

On Windows, use `flash.cmd --port COM7`. Substitute your actual port.
The default command updates only the application. For a first installation or
an incompatible old partition layout, follow the firmware guide's `--full`
instructions. These images support the current PWKS2 ESP32-S2 hardware only.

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
