# TORQNYA-S2 (PWKS2)

## A Programmable Pocket Device

User manual · Third edition · [Screen gallery](images/README.en.md) · [中文](user-manual-illustrated.md)

Firmware v1.10.56 · Updated 2026-12-08

### 1. Meet the TORQNYA-S2

It's a little pocket device you can program in Python. If you've ever thought “I could make something with that,” this is the sort of thing I built it for.

New to programming? Give an AI assistant the SDK docs and tell it what you'd like to make. A game, a clock, a text reader, or a temperature display with a sensor plugged into the side can all start with one Python file.

I use mine to remember passwords, generate TOTP codes, and sign in to websites with FIDO2. When I get tired of typing the same command, I save it as a script and let the device type it for me.

You can use it as a password manager, a USB gadget, a tiny development board, or an electronic toy that's entirely your own.

### 2. Startup, the clock, and the two lights

#### 2.1 Startup and the lock-screen clock

Flip the power switch on the bottom or plug in a USB cable. A little cat blinks hello, then the lock-screen clock appears.

![The cat on the startup screen](images/startup-front.png)

The clock shows the time, date, and battery level. The three labels along the bottom of the screen line up with the physical buttons. Hold the device upright and you'll see O, ▲, and X from left to right.

![Lock-screen clock with Unlock, Light, and LED along the bottom](images/clock.png)

#### 2.2 Lock-screen buttons and lights

- **O (F3, Unlock)** opens PIN entry. Press X on the right (Back) to return to the clock.
- **▲ (F2, Light)** turns the OLED into a night-light. Turn the wheel to change how much of the screen lights up white.
- **X (F1, LED)** turns on the white LED flashlight. Turn the wheel to adjust brightness. Press the wheel or Off to switch it off.

![The white strip of the OLED night-light](images/oled-light.png)

![Brightness control for the white LED flashlight](images/white-led.png)

Both lights work while the device is locked. Handy when a USB cable slips under the desk in the middle of the night.

#### 2.3 Entering the startup PIN

Turn the wheel on the right to pick a digit. Under System → Security → Boot PIN, you can choose how to enter it.

**Button confirm.** Turn to the digit you want, press Next on the left to enter it, and press Verify on the last digit.

![PIN entry in Button confirm mode](images/pin-button.png)

**Reverse confirm.** Turn to the digit you want, then reverse direction to enter it. I like this one. It feels a bit like dialing the combination on an old safe.

![PIN entry in Reverse confirm mode](images/pin-reverse.png)

When changing your PIN or opening web management, use the button to confirm each digit.

Three wrong attempts block that round. Restarting opens another round and keeps the running count. Nine consecutive failures erase the internal keys and restore PIN `1234`. A correct PIN clears the count. After erasure, the new PIN cannot open the old secure volume.

### 3. The main menu

Unlock the device to reach the main menu. Turn the wheel to choose an item and press it to open it. The labels along the bottom tell you what each button does on that screen, such as Open, Next, or Back.

![Password selected in the main menu](images/home-password.png)

- **Scripts** types saved text or scripts into your computer.
- **Password** holds your accounts, passwords, and TOTP codes.
- **Playground** runs your Python apps.
- **System** holds the device settings.

#### 3.1 Scripts

##### 3.1.1 Saving and selecting a script

I keep frequently used commands, server settings, and long arguments in text files under `scripts/` on the card. When I need one, I pick the file from the Scripts menu.

![A file selected in Scripts, ready to type](images/scripts.png)

##### 3.1.2 Typing a script over USB

Place the cursor where you want the text. Press Type or click the wheel and the device types out the file, including line breaks. To see exactly what it'll type, try it in a blank text document.

#### 3.2 Password

I started building this thing because I had too many passwords to remember. Now I can file accounts under Work, Personal, or Server and keep each username, password, verification code, and note together.

![An account folder with the Open action](images/password-folder.png)

##### 3.2.1 Viewing and typing account details

Connect the device over USB and click the username field on the website. On the device, open Password and turn the wheel to find the account. Press Open to enter a folder.

![Account selected with User, Pass, and Back available](images/password-actions.png)

- Press **User** to type the username. The device adds a Tab to move the cursor to the password field.
- Press **Pass** to type the password. If the site asks for a verification code, click that field and briefly press the wheel to type the current TOTP code. You decide when to press Enter.
- Hold the wheel down to see account details. Turn it to reach the notes and press **Back** to return.

![Account details showing a sample username, password, and TOTP code](images/account-detail.png)

USB keyboard output primarily supports ASCII characters. The device can also display Chinese and Japanese text in account names and notes.

##### 3.2.2 Creating an account

Inside a Password folder, hold the right-hand Back button for about 0.7 seconds. Enter a name for the account, then choose a username. You can generate one, type your own, or pick a preset.

![Entering a name for a new account](images/new-name.png)

The third step generates a 20-character password. Open Opts to generate another one or change the length to anywhere from 8 to 64 characters.

![Generated password with the Opts button below](images/new-password.png)

On the final screen, User and Pass let you type the new details into your computer before saving. Choose Save to keep the account. For a Chinese account name or a long note, I usually reach for the web interface.

![Save selected on the final account creation screen](images/new-confirm-save.png)

Accounts live on an encrypted volume on the microSD (TF) card. Its key is tied to the device. To move accounts to another device, use Backup & restore in the web interface.

##### 3.2.3 Adding TOTP codes to an account

You can keep those changing digits a website asks for alongside its password. In **Accounts & passwords** on the web interface, edit the account, expand **TOTP settings (optional)**, enter the site's Base32 secret or its `otpauth://` URI, and save.

![Account editor showing a sample TOTP code and the TOTP settings section](images/web-account-en.png)

Choose the site's algorithm (SHA1, SHA256, or SHA512), code length (6 or 8 digits), and update interval. Once saved, the current code appears in the account details on both the device and the web interface.

#### 3.3 Playground

Now for my favorite part. If the device doesn't do what you want yet, write an app for it.

MicroPython is built in. Edit a `.py` file, copy it to the card, and run it. There's no firmware to compile or flash when you change your app.

##### 3.3.1 Installing and running an app

1. Open the microSD card using a card reader or USB SD mode. Put the program in `playground/`. If it uses data files, put them in its app directory under `playground_data/` as described in the developer guide.
2. Eject the disk on your computer and return control of the card to the device.
3. Open Playground, turn the wheel to select the program, and press Run.

![Python app selected in Playground](images/playground.png)

##### 3.3.2 Using the wheel and screen in a game

The SDK's interactive demo draws a little box. Turn the wheel and the box moves left or right. Press Fill to switch between an outline and a solid box, or Reset to bring it back to the middle. The demo uses `appui`. You can use the same API to draw text, shapes, and bitmaps and to read the wheel and all three buttons.

![Interactive appui demo with Fill, Reset, and Exit controls](images/appui-demo.png)

Want to turn it into a game with an AI assistant? Give it the SDK docs and the demo, then describe how you want to play.

> Write me a little game for the TORQNYA-S2 and its 128×64 monochrome OLED. Turn the wheel to move the character and press the right button to quit. Use the project's appui API to draw the interface.

Copy the file over and give it a spin. If the character goes the wrong way, tell the assistant which way you turned the wheel and where you wanted the character to go.

##### 3.3.3 Hardware access and external I/O

The SDK also includes hardware access examples. Apps for Wi-Fi scanning and infrared control are available separately. Playground apps run after unlocking and can read and write app data, access unlocked storage, and use some of the hardware.

The 14-pin expansion connector lets you plug in external modules. Use GPIO to drive an LED or read a digital input, or connect sensors and other devices over I²C, SPI, or UART.

![14-pin expansion connector as seen with the device held upright](../sdk/docs/images/torqnya-s2-ex-io-pinout.png)

Hold the device upright and pin 1 is at the bottom right. The ADC labels show what the chip can do. In this firmware, ADC1 is reserved for battery measurements.

| Pin | Signal | Function |
| --- | --- | --- |
| #14 through #10 | EX_IO1 through EX_IO5 | GPIO1 through GPIO5, respectively |
| #9 | EX_I2C_CLK | I²C SCL / GPIO37 |
| #8 | EX_I2C_DAT | I²C SDA / GPIO40 |
| #7 | EX_SPI_MOSI | SPI MOSI / GPIO38 |
| #6 | EX_SPI_MISO | SPI MISO / GPIO35 |
| #5 | EX_SPI_CLK | SPI SCK / GPIO36 |
| #4 and #3 | GND | Ground |
| #2 | EX_+3.3V | 3.3 V power output |
| #1 | 5V_VBUS | 5 V power input/output |

You can map UART to available GPIOs. **GPIO signals use 3.3 V logic. Pin 1 carries 5 V power.** Use level shifting for 5 V signals and a suitable driver and supply for motors or relays. Pin functions and hardware reservations are listed in the [external hardware guide](../sdk/docs/EXTERNAL_HARDWARE.md).

##### 3.3.4 Leaving an app

Press Exit at the bottom of the screen. In an interactive app, holding the right button for about two seconds also gives control of the screen back to the system. If Python is stuck in a low-level call, you may need to restart the device.

#### 3.4 System

![Settings categories in System](images/system-top.png)

##### 3.4.1 Display settings

**Display** shows information about the current clock face and lets you adjust the hardware brightness of the entire OLED.

![OLED hardware brightness setting](images/oled-brightness.png)

##### 3.4.2 Time settings

**Time** offers Manual, Wi-Fi sync, and Display timezone. For manual adjustment, turn the wheel to change a value, press Next to move through the date and time fields, then press Save. For Wi-Fi sync, configure a network in the web interface first.

![Setting the date and time manually](images/time-manual.png)

##### 3.4.3 Security settings

**Security** lets you change your PIN, choose the startup PIN entry method, set the auto-lock interval, and select the FIDO2 sign-in mode.

![Change PIN and Boot PIN in the Security menu](images/system-security.png)

Under System → Security → FIDO login, the default is a PIN followed by a button press. Button only is a mode specific to this device. For sign-in, a physical button press takes the place of local PIN verification.

##### 3.4.4 Registering and signing in with FIDO2

Once you have chosen a sign-in mode, start registration or sign-in from the website. The device will bring up the confirmation screen.

**Registering for the first time.** Connect via USB, unlock the device, and wait for secure storage to be ready. On the website, choose to add a security key or passkey. Check the site and account on the device screen and press the button to confirm. If a PIN is needed, follow the prompt on the computer or device.

![On-device confirmation for FIDO2 registration](images/fido-register.png)

**Signing in later.** Choose your registered security key on the website. The device receives the request in the background and brings up the sign-in screen. Press the button indicated on the screen to confirm.

![On-device confirmation for a website sign-in](images/fido-login.png)

If you have several discoverable accounts for the same site, use the wheel to choose which one to sign in with.

![Choosing between discoverable FIDO2 accounts](images/fido-account.png)

Manage saved credentials on the FIDO2 tab in the web interface. The device stores up to 500 FIDO2 credentials and uses CTAP2. It does not support legacy U2F/CTAP1.

##### 3.4.5 USB & Web connections and disk modes

**USB & Web** opens web management, switches between USB SD and USB Key disk modes, and configures USB Serial and the HID keyboard.

![Web configuration and USB SD in the USB settings menu](images/system-usb.png)

The same USB-C data cable handles keyboard input and FIDO2 in everyday use and carries network traffic when you open web management. To access files from your computer, choose a disk mode in USB & Web.

| What you want to do | Disk mode |
| --- | --- |
| Copy apps, scripts, or other files on the microSD card | USB SD exposes the card to the computer. |
| Open files inside the secure volume | USB Key gives the connected computer access to the decrypted contents. |

While the computer has the disk, the device pauses access to that file system. When you're done, eject the disk on the computer first, then leave disk mode on the device.

##### 3.4.6 Web configuration

Ask me to enter a whole TOTP secret with a wheel and I'll probably go looking for a keyboard. That's why I built a web interface. It runs on the device itself. All you need to connect is a USB data cable.

1. Connect the device to your computer, unlock it, and open System → USB & Web → Web configuration.
2. Enter your current PIN on the device and wait for the computer to recognize the USB network interface.
3. If the browser doesn't open automatically, visit `http://192.168.7.1/`.

![Device displaying the address of the web interface](images/web-ready.png)

The interface supports English and Simplified Chinese. Use the tabs across the top to switch tasks. Accounts are organized into folders. Click **View / edit** to open the form on the right.

![Accounts and passwords in the English web interface](images/web-password-en.png)

When a web action asks to view, change, delete, or export data, the device shows you the request. Press the left button to approve or the right button to cancel.

![Physical confirmation prompt for a web action](images/web-confirm.png)

The management session expires after 15 minutes of inactivity. During the session, the device uses USB networking, turns off Wi-Fi, and pauses its regular keyboard, FIDO2, disk, and serial functions. Exit web management to return to normal USB operation.

##### 3.4.7 Custom clock faces

Use Python to draw an analog dial, or a little cat that moves as time passes. Plug in a temperature and humidity sensor and you can read it across your desk while the device is locked.

On the **Clock face** tab, choose a UTF-8 Python file up to 16 KiB. Click **Add / replace**, confirm on the device, and return to the lock screen to see your face.

![Uploading or removing a custom clock face in the web interface](images/web-clock-en.png)

The face lives in its own partition and runs while the device is locked. To go back to the system clock, click **Delete custom face / restore default**. If the script fails, the system tries to fall back to the default face. If the device hangs at startup, hold the left button (F3) while powering it on to skip the custom face for that boot. You can then replace it in the web interface.

##### 3.4.8 Backup and restore from the web interface

To move accounts to another TORQNYA-S2, open **Backup & restore** in the web interface. Accounts, passwords, linked TOTP data, FIDO2 credentials, and notes go into one encrypted file.

![Encrypted backup export and restore controls](images/web-backup-en.png)

**Export.** Click **Generate encrypted backup** and confirm on the device. Download the file and keep a separate record of the eight words the device generates. You'll need both to restore it.

**Restore.** On the destination device's web interface, select the backup file, enter its eight-word passphrase, and confirm on the device. **Restoring overwrites the destination's existing accounts, TOTP data, FIDO2 credentials, and notes.** If both devices hold accounts you want to keep, export a backup from the destination first.

The destination keeps its own PIN, Wi-Fi configuration, and system settings. The backup excludes unlinked TOTP entries, Playground apps, and custom clock faces.

##### 3.4.9 Storage and the secure volume

**Storage** creates a secure volume on a new microSD card. The device checks an existing volume each time you unlock. If it shows `Key image cannot open`, choose **Keep** on the right to preserve the image, or **Rebuild** on the left to confirm a replacement.

![Encrypted image rebuild confirmation](images/key-rebuild.png)

Rebuilding requires 64 MiB of extra space. The screen shows `Init K …%`, and the device removes the old image once the new volume mounts. The new volume is empty. Use a previously exported encrypted backup to get your accounts, TOTP data, and FIDO2/SSH credentials back.

![Secure volume initialization progress](images/storage-progress.png)

##### 3.4.10 Device information and firmware updates

**Device** shows the firmware version. Choose USB FW Update here when you want to flash the firmware.

Before upgrading from v1.10.55, unlock once with the correct PIN and save your encrypted backup and its eight-word passphrase. Firmware v1.10.56 adds a PIN journal partition. Follow the [dedicated upgrade procedure](getting-started.en.md#upgrading-from-v11055-to-v11056) to check and migrate the layout.

![Firmware version and USB FW Update in the Device menu](images/system-bottom.png)

### 4. First-time setup

1. **Insert the card and power on.** The microSD card holds programs, scripts, and encrypted data. Flip the bottom switch or connect USB. When the clock appears, press O on the left to unlock. A newly initialized device uses PIN `1234`. The clock and lights also work without a card.
2. **Create a secure volume on a new card.** Open System → Storage → Create secure storage and choose Create. The device creates a 64 MiB encrypted volume. Keep the device powered and the card inserted until it finishes. Skip this step if the card already has a working secure volume.

    ![Creating secure storage on a new card](images/storage-create.png)

3. **Choose your own PIN.** Open System → Security → Change PIN. Enter the current PIN, then enter and repeat the new one.

    ![Entering a new PIN](images/change-pin-new.png)

4. **Set the time.** Use System → Time to set it manually, or sync from your computer or over Wi-Fi.
5. **Try an account.** Create a test account in the web interface. Open a text editor on the computer and try User and Pass on the device.
6. **Make your first backup.** Export the encrypted file from Backup & restore and keep its eight-word passphrase separately.

### 5. Common questions

#### 5.1 Why does the device stay on when I turn the switch off with USB connected?

The bottom switch controls battery power. With USB plugged in, the computer still supplies power. To power down completely, turn off the battery switch and disconnect USB and any external supply.

#### 5.2 Why do some characters come out wrong when the device types a password?

Look at the punctuation. If letters are fine but symbols come out wrong, the computer and the device probably have different keyboard layouts. Under HID keyboard, select the one your computer uses, such as English US or Japanese JIS.

![Choosing the HID keyboard layout](images/hid-layout.png)

#### 5.3 Why are my TOTP codes being rejected?

Sync the device clock first. TOTP uses UTC, so changing the display time zone only changes what you see on the clock face. If the codes still don't match, check the secret, algorithm, number of digits, and update interval against the site's settings.

#### 5.4 Why can't I open the web interface?

After you enter your PIN on the device, its screen should show the management address. Once the computer recognizes the USB network interface, open `http://192.168.7.1/` directly. If it won't connect, check that the cable supports data, review your browser proxy settings, and see whether another network on the computer uses the same address range.

#### 5.5 Why won't the computer eject the microSD card?

Close any editor, file manager, or terminal window using files on the card, then eject the disk again.

#### 5.6 Why does my Python app stop responding?

Check whether it's waiting for a peripheral or stuck in a loop with no exit condition. Hold the right button for about two seconds to leave the interactive screen. If a low-level call is stuck, restart the device and check the script.

#### 5.7 What if I forget my PIN?

There's no PIN recovery feature. To recover your accounts, use a previously exported encrypted backup and its eight-word passphrase on a destination device with a working secure volume.

#### 5.8 Why does the device turn off when the battery is low?

If the battery voltage stays low while the device isn't charging, it asks you to charge it, turns off the OLED and white LED, and enters deep sleep. Connect power to charge it, then restart it manually.

![Low-battery warning before deep sleep](images/low-battery.png)

**Replacing the battery.** The original is a 200 mAh lithium-ion cell, and the charging current is 500 mA. Check the replacement cell's permitted charging current. Stop using a cell that swells or becomes unusually hot.

### 6. Developer resources and downloads

- Find the SDK, API reference, hardware specifications, and example programs on the [GitHub project page](https://github.com/jiamu-w/TORQNYA-S2_PWKS2).
- Download firmware and software from [Releases](https://github.com/jiamu-w/TORQNYA-S2_PWKS2/releases).
- I've written about how I designed and built the device on the [Hackaday.io project page](https://hackaday.io/project/207239-torqnya-s2-your-pocket-sized-maker-companion).

### 7. One last thing

I never set out to put every feature I could think of into the firmware.

Maybe today it's a clock. Tomorrow it's reading sensors. A few days later you've turned it into some strange little electronic toy of your own. If you make an app you like, I'd love to see it.

**Have fun with it.**
