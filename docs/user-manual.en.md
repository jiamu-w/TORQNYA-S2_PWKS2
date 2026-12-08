# PWKS2 User Manual

Applies to **firmware v1.10.56** · ESP32-S2 · 128×64 monochrome OLED. Updated 2026-12-08.

[中文说明书](user-manual.md) · [Complete screen gallery](images/README.en.md) · [Image provenance](images/README.en.md)

Reading path: [Product introduction](../README.md) → this manual → [Developer guide (Chinese)](../sdk/docs/DEVELOPER_GUIDE.md).

PWKS2 combines local account tools with a programmable portable device. Python applications copied to the TF card can provide custom interfaces and peripheral logic. Developing applications against compatible firmware does not require recompiling or reflashing firmware; section 7 covers installation, AI assistance and available applications.

This manual describes the current source implementation. OLED illustrations are computer renders of
the production UI, using synthetic accounts and times. Web illustrations show the production HTML/JS
in a browser with simulated device responses. These are not device photographs or hardware acceptance results.
OLED menus mainly use English; the management website supports Simplified Chinese and English.

## 1. Controls

With the screen facing you, the three bottom buttons are arranged as follows:

| Physical position | Name used in this manual | Typical actions |
| --- | --- | --- |
| Bottom left | F3 | Open / Next / Save / OK / User |
| Bottom center | F2 | Pass / Opts / More / Next |
| Bottom right | F1 | Back / Cancel / Exit |

**The footer shows action names only, without F1/F2/F3 labels. Press the button below the action.**
The manual uses the hardware names to explain controls. An empty position means no action;
the current screen's labels take precedence.

Turn the encoder to navigate or change a value. Press it to open or confirm where supported.
Selected list items appear enlarged in the center. Lists stop at either end and do not wrap.
Long selected labels may scroll within their row. Returning to a menu normally restores its selection.
Password uses distinct tap and hold actions, described in section 4.

The USB product name shown to the host is **TORQNYA-S2**. Project and firmware documentation retain the PWKS2 name.

## 2. First use and unlocking

Trusted startup shows a front-facing cat blinking on a 128×64 fullscreen canvas, with no normal startup text.
Successful startup displays it for at least about half a second, then opens the locked clock.
Do not interrupt initialization. Security initialization errors take priority over the animation.

![Startup initialization](images/startup-front.png)

1. Install a suitable TF/microSD card. The locked clock and flashlights work without a card;
   credential storage requires the encrypted volume.
2. Power on to the locked clock. The initial PIN is **1234**; use your own PIN if it has been changed.
3. Press F3 (Unlock) to open PIN entry. F1 (Back) clears input and returns to the clock.
   In the default mode, turn to choose a digit, press bottom-left Next to confirm each digit,
   and press Verify for the final digit.
4. On each unlock, the device checks the `key.img` header and tries to mount the volume before handling menu operations or starting FIDO2. It also creates missing `scripts`, `playground`, and `playground_data` directories.
5. For a new card without a secure volume, open **System → Storage → Create secure storage** and select Create.
   This creates a fixed **64 MiB** `key.img`. Provide enough free space and stable power;
   do not interrupt initialization or remove the card. An existing valid volume does not need recreation.
6. Change the default PIN under **System → Security → Change PIN**, set the clock, and match the HID keyboard layout to your computer.

![Locked clock](images/clock.png)

![PIN entry](images/pin-button.png)

![Create secure storage](images/storage-create.png)

### Secure volume check and rebuild

When the device confirms that the image is invalid, it displays `Key image cannot open`. Press **Keep** at the bottom right to preserve the image and return Home. Press **Rebuild** at the bottom left to confirm creation of an empty volume. For ordinary read errors, check the card and power first. The rebuild prompt requires a confirmed invalid image.

![Encrypted image rebuild confirmation after unlocking](images/key-rebuild.png)

Rebuilding requires **64 MiB** of additional free space. Creation and rebuild show `Init K …%`. The device removes the old image after the new volume mounts. **The replacement volume is empty.** Use a separate encrypted backup to restore passwords, TOTP data, and FIDO2/SSH credentials.

![Secure volume initialization progress](images/storage-progress.png)

The secure volume is tied to device keys. A raw `key.img` is a whole-volume snapshot for use with the original device keys. For migration, use [unified encrypted backup](#9-files-backup-and-restore).

When the battery remains at or below **3.30V** without an active charging signal, the device
shows a warning for at least 3 seconds, turns off the OLED and white LED, and enters deep sleep.
Runtime checks require 3 consecutive low readings at 1-second intervals; startup also checks the battery.
An active GPIO11 charging signal permits boot and operation at low voltage. Once the warning appears,
shutdown remains latched. USB terminal traffic, buttons and timers cannot wake deep sleep.
Charge and manually reset the device to check voltage and charging again. CHRG indicates active charging;
a connected cable or a full battery does not necessarily assert it. Physical reset still starts the boot check.
See [low-battery protection](#2-first-use-and-unlocking) for shutdown and hardware limits.

![Low battery warning](images/low-battery.png)

### Battery, physical switch and hardware specifications

The hardware maintainer confirmed the battery and switch details on 2026-10-29. Software behavior was checked against current source; unspecified ratings are not inferred from a generic development board.

| Item | Current specification or condition |
| --- | --- |
| Processor / Python | ESP32-S2; MicroPython v1.29.0 |
| Display | 128×64 monochrome OLED; hardware brightness 1–100% with segmented steps |
| Controls | Push rotary encoder; three buttons, left to right F3, F2, F1 when facing the screen |
| Internal battery | **200mAh lithium-ion battery** |
| Charging current | **500mA**; actual charging depends on cell condition and the charging circuit |
| Charge detection | TP4057 CHRG on GPIO11; low means actively charging, not USB presence |
| Physical power switch | Controls battery power; **does not interrupt USB power**. OFF with USB attached does not guarantee the device is unpowered |
| Battery indication | GPIO10 ADC with a 1/2 divider; percentage is estimated from voltage, not a precision capacity measurement |
| Low voltage | ≤3.30V without active charging; three consecutive runtime samples trigger the warning and deep sleep; see the charging exemption above |
| Storage | TF/microSD applications and data, one fixed 64MiB encrypted volume; separate internal 64KiB clock partition |
| External connector | 14 pins: GPIO1–5, I²C, SPI, 3.3V output, 5V VBUS input/output and ground; UART can use free GPIOs |
| Logic levels | 3.3V logic; a 5V VBUS power pin does not make GPIOs 5V tolerant |
| Other hardware | RTC, white LED, infrared TX path, 2.4GHz Wi-Fi and native USB |
| Ratings still to confirm | Nominal/full-charge cell voltage and permitted charging rate, protection circuitry and switch power path, connector current limits, dimensions, weight, rated runtime and charging time |

**500mA for 200mAh is approximately 2.5C**. Compatibility must be checked against the actual cell's permitted charging rate; this does not establish a 24-minute charging time or a runtime claim. Battery capacity, charging current and connector current ratings are distinct specifications.

Before using the switch, finish applications that write data, safely eject exported disks on the computer and allow backup/import to finish. Removing all power requires battery power to be switched off, USB disconnected and any external VBUS source removed. The switch does not perform a safe eject; low-voltage deep sleep does not physically disconnect external module power.

Read the [14-pin wiring and resource guide](../sdk/docs/EXTERNAL_HARDWARE.md) before attaching modules. Connector current limits and simultaneous power sources require the actual board's power-path specifications.

![TORQNYA S2 EX_IO connector pinout](../sdk/docs/images/torqnya-s2-ex-io-pinout.png)

The drawing shows a 2×7 connector at 2.54mm pitch from the user's perspective with the device held upright. Its top, bottom, left and right match the physical device; pin #1 is at the bottom right. Signals use 3.3V logic; #1 is a 5V power pin. ADC labels describe chip capabilities; the current firmware still reserves ADC1 for battery measurement.

## 3. Locked clock and flashlights

The clock shows time, date, weekday and battery status. Battery percentage is estimated from voltage,
rather than measured by a calibrated fuel gauge. `--:--:--` indicates unavailable time; unlock and set the clock.

| Action on the clock | Result |
| --- | --- |
| F3 (Unlock) | Open PIN entry |
| Turn or press encoder | Custom clock input; no action on the default clock |
| Bottom-right LED (F1) | Open white LED light |
| Bottom-center Light | Open OLED light |

![White LED light](images/white-led.png)

The white LED starts at 50%. Turn to adjust in 1% steps from 0–10%, then 5% steps above 10%.
Press the encoder or bottom-right Off to switch it off and return. The level is retained during this boot,
not across power cycles. The header updates time and battery once per second.
With settled input, released buttons and no USB session, this mode can use Light Sleep.

![OLED light](images/oled-light.png)

The OLED light changes the white area in 5% steps: 0% is black and 100% is white.
Use the bottom-right button to return. This is separate from the hardware contrast setting,
**OLED brightness**. Neither flashlight requires unlocking.
An active USB connection may prevent sleep; battery life depends on light levels and connection state.

## 4. Password: accounts, passwords, TOTP and notes

![Password on Home](images/home-password.png)

Home has four entries: **Scripts, Password, Playground and System**.
Their original 20×20 outline icons depict a script file, lock, gamepad and gear, respectively. Icons have no surrounding frame and share the vertical center of the 24px menu titles.
TOTP is integrated into Password; there is no separate TOTP or Tools entry.

![Account actions](images/password-actions.png)

| Input | Account selected | Folder selected |
| --- | --- | --- |
| Turn encoder | Select another record | Select another folder |
| Bottom-left User / Open | Type username followed by one Tab | Open folder |
| Bottom-center Pass | Type password, without Enter | No action |
| Tap encoder | Type current TOTP, without Enter | Open folder |
| Hold encoder | Open account details | No action |
| Tap bottom-right Back | Parent folder; Home at root | Same |
| Hold bottom-right Back for about 700 ms | Start account creation in this folder | Same, including an empty folder |

Focus the correct input field on the computer before typing. Username output adds one Tab;
password and TOTP output do not submit the form. Holding Pass does not repeatedly type.
TOTP requires a configured secret and a correct UTC clock.
`Hold Back: New` appears briefly on entering a folder; `Back/New` remains at the right.
Holding Back changes the hint to New and shows progress. Use Back for parent navigation;
subfolders do not display `../`.

### Viewing an account

![Account detail](images/account-detail.png)

Hold the encoder. The first page shows username, password and a 24px TOTP code.
Turn through the fields and onward to notes; longer notes have additional pages.
Navigation stops at either end. Use the bottom-right button to return.
The detail page reveals sensitive content, so consider who can see the screen.

![Account notes](images/account-notes.png)

Optional TF font packs enable Chinese/Japanese account names, usernames and notes.
The list displays up to 60 UTF-8 bytes, typically 20 common CJK/kana characters;
stored names can contain up to 79 UTF-8 bytes. Missing glyphs use placeholders.
Display support does not add Unicode HID typing; see section 8.

### Creating an account on the device

Hold bottom-right Back in Password to start the four-step wizard:

1. **Name:** turn to select a–z; press the encoder to append. Delete removes the last character;
   bottom-left Next proceeds.
2. **Username:** select Random 6, Custom or Preset. Custom uses the same letter editor.
   Preset reads entries from `user_def` in the key volume. Finish the selection, then choose Next.
3. **Pass:** a 20-character random password is generated by default. Opts opens Length
   (**8–64 characters**) and Regenerate. A length change regenerates only after Apply;
   canceling keeps the current password.
4. **Final confirmation:** turn to select User, Pass or Save, then press the bottom-left action.
   User and Pass may type to the computer before saving. **Only Save stores the record and exits.**

![Name entry](images/new-name.png)

![Password length](images/new-length.png)

![Final confirmation](images/new-confirm-save.png)

Long content wraps and supports pages or More preview. The moving left arrow at the right indicates
an encoder-press action; Add, Select, Apply or View explains that action.
On final confirmation, encoder press only opens a preview when available; it does not send or save.
Back returns a step; Cancel on the first step abandons the record.
Failures keep the current step and do not substitute an old random result.
For Chinese names, complex usernames, TOTP or notes, use web management.

## 5. USB web management

![Management URL](images/web-ready.png)

1. Unlock and open **System → USB & Web → Web configuration**, then enter the current PIN on the device.
2. USB switches to the network-management profile. After the computer recognizes the adapter,
   visit **http://192.168.7.1/**. A browser launch is attempted, but automatic opening is not guaranteed.
3. Alternatively, focus the browser address bar and press bottom-left URL to type the address and Enter.
4. Choose Simplified Chinese or English at the top right. Viewing secrets, saving, deleting,
   exporting and importing require confirmation. Read the operation on the device, then choose
   bottom-left Allow or bottom-right Cancel. Turning or pressing the encoder does not authorize it.
5. On the device management main page, choose Back to exit. The session expires after 15 minutes without page activity.
   Clicking, typing and scrolling restart the idle timer; background polls do not. After expiry, return and enter again.

![English web management](images/web-settings-en.png)

Management pauses FIDO2, ordinary keyboard typing, USB disks and serial, and turns Wi-Fi off.
Exit restores the daily USB profile; Wi-Fi does not reconnect automatically.
The automatic-lock timer is suspended while managing.
HTTP has no TLS: use a trusted computer over direct USB, without forwarding access to an untrusted network.

### Management pages

| Page | Purpose |
| --- | --- |
| Settings | OLED brightness, display time zone, boot entry and FIDO login policy; UTC or computer time |
| Accounts & passwords | Create, view, edit, delete, search the current folder, create folders, move accounts, set TOTP and notes |
| FIDO2 | Inspect credentials, edit local notes and delete; website registration happens outside management |
| Wi-Fi | Store up to 24 time-sync networks and the NTP host; no scanning or connection while managing |
| Clock face | Upload trusted Python, install/replace or delete to restore the default; device F3 approval |
| Backup & restore | Download portable backups or upload restores, with device approval |

### Custom lock-screen clock

![Clock face management](images/web-clock-en.png)

Select a UTF-8 `.py` file (up to 16KiB), choose install/replace, and approve on the device with F3.
The web page manages source without executing or previewing it. Return to the locked clock to see the result.
With a usable custom face installed, the display stays black until its first frame, avoiding a flash of the default clock.
On the locked clock page, update(ctx) runs at most once per second
and must return within one second. Native PIN, torch and low-battery handling retain control.
Without a script or after a runtime failure, the default clock appears. Deletion and restoring the default clock are available only through web management; Display → Clock face is read-only.
Hold F3 during power-on to skip a faulty script for this boot, then unlock and delete or replace it.
Only install trusted code: it runs before unlock in the shared VM and has access to low-level modules.
Upgrade both the application and the partition table for the new 64KiB tail partition.
See the [clock development guide](../sdk/docs/CLOCKFACE.md) for wiring and the API.

![Account and TOTP in browser](images/web-account-en.png)

Desktop pages place the list beside the editor; narrow screens stack them. Choose New account or View / edit
to open the form. Advanced TOTP settings are collapsed initially. Unsaved edits prompt before leaving;
drafts are not stored in the browser. Settings use named choices, UTC offsets and brightness sliders.
The session bar shows connection state and time remaining before idle expiry. Re-enter management on
the device after expiry. Result messages stay visible near the bottom; check the outcome before repeating
a request that failed or timed out, since it may already have completed.

Open View/Edit before editing an existing account. Saving still needs device confirmation.
The editor and unsaved changes remain after one minute or when the browser goes into the background.
Closing the editor or switching accounts offers Keep editing / Discard. Leaving the page, exiting
management or session expiry still clears its contents; backgrounding does not extend the session.
TOTP preview authorization still expires after 60 seconds, stopping code refresh while retaining the editor.
Create a folder before moving an account into it. Move opens a folder list with 20 folders per page;
browse into the destination or use Parent folder / Password root, choose Move here, then approve with F3.
Cancelling the picker does not move anything. Moves rename the existing file within the volume and reject name collisions.

![Choose a move destination folder](images/web-move-en.png)

Device and browser lists show folders first, then files, with case-insensitive name ordering within each group.
Browser lists have 20 items per page.
Use Rename beside a file or folder, enter a new name without a path, then approve on the device with F3.
Nonempty folders are supported; the operation renames directory entries without copying contents.
Existing account names are read-only in the editor; change names using the list action.
Delete still requires F3 approval. It removes the selected account file without reading its contents or OTP,
or checking a content revision; external OTP files remain.
Changing a TOTP secret creates a new OTP file. Removing TOTP or deleting an account only removes
the reference; external OTP files remain because other records may share them.

For TOTP, paste the website's Base32 secret or `otpauth://` URI.
Algorithm, Digits and Period **must match the website**, rather than being chosen arbitrarily.
SHA1, 6 digits and 30 seconds are common, but apply only when the website uses those values.
Supported parameters are SHA1/SHA256/SHA512, 6/8 digits and periods of 1–120 seconds.
TOTP uses UTC; changing the display time zone does not correct a bad UTC clock.
The secret is not read back as an ordinary browser form field.

## 6. FIDO2 authentication

After unlocking with key storage ready, FIDO2 runs in the background alongside keyboard HID.
No dedicated FIDO page is required, and Home has no FIDO entry.

1. On the website, choose to add a security key/Passkey.
2. A registration or sign-in prompt appears on the device. Check the operation, RP and account.
3. If a PIN is needed, the client may request the shared PIN on the computer or request on-device PIN entry.
4. Choose bottom-left OK to approve, bottom-right Cancel to reject, or center More to read additional text.
5. For discoverable login with multiple accounts, turn to select an account and approve it;
   complete any following confirmation shown for that sign-in.

![FIDO2 registration](images/fido-register.png)

![Discoverable account selection](images/fido-account.png)

Turning the encoder during an ordinary confirmation does not exit authentication.
Rotation is used by account selection and on-device PIN entry where appropriate.
An RP string is an operation hint, not proof that the computer or website is trustworthy.
This implementation provides FIDO2 only, without U2F/CTAP1. Up to 500 credentials share the capacity;
signature counters are zero. Acceptance by Google, GitHub, Microsoft, SSH and other clients must be
tested separately; these screenshots do not establish certification or compatibility.

Login policy is under **System → Security → FIDO login**. Backups are available only on the web Backup & restore page; credential management remains on the web page.
Delete a credential through the browser FIDO2 page: entry requires the device PIN and deletion requires
Allow on the device. Deletion does not remove the website binding or old computer backups.

The default **PIN + confirm** policy performs PIN verification as required.
Optional **Button only** replaces PIN with a button for some built-in-UV login requests and returns a UV flag.
This is a nonstandard policy; it does not establish actual PIN verification or prevent a computer's
ClientPIN prompt. A normal PIN change preserves credentials. There is no ordinary forgotten-PIN bypass.

During `ssh-keygen -K`, turn to select resident SSH keys across applications, press F3 to export the selection or F1 to cancel. Long labels scroll horizontally; reading and export preparation show a waiting panel.
Only keys created as resident keys are enumerated. Selection has no ordinary waiting timeout; actual processing remains bounded.
Use `scripts/ssh_credential_id.py` to inspect the public handle in a local `id_ecdsa_sk` or `id_ed25519_sk` file. See [SSH credential enumeration](#6-fido2-authentication).

## 7. Scripts and Playground

![Playground files](images/playground.png)

**Scripts** lists keyboard text files in TF `scripts/`. Select Type or press the encoder to type
the file content into the focused computer field. It does not execute Python code in that file.

**Playground** browses Python files and subfolders under TF `playground/`.
Use Run/encoder press for a program, Open for a folder, and Back for parent navigation.
Finite programs show the Pixel Cat working indicator and may publish a result list.
Interactive programs can provide their own full-screen interface.

![Interactive example](images/appui-demo.png)

Turn through results and use the primary button or encoder to open details; Back returns.
Follow each interactive app's footer. Holding the bottom-right button for about **2 seconds**
provides a system UI-revocation escape, but **revoking the UI does not forcibly terminate Python**.
A stuck loop or blocking call may still require a device restart.
FIDO2 and automatic locking pause while a Playground job runs, and resume after it finishes and cleans up.
Playground is a trusted-code environment with access to unlocked storage. Run only trusted programs.
See the [standalone Playground documentation](../sdk/README.md) for development and deployment.

### Install applications without compiling or flashing

With compatible firmware, an application is a `.py` file. Edit it on your computer, place the entry under the TF card's `playground/`, and put its data under `playground_data/<app_id>/`. Use a card reader or **System → USB & Web → USB SD**; do not install applications on USB Key.

Safely eject on the computer, wait for storage to return to Off, then select the file in Playground. Repeat after edits; USB FW Update is not needed for normal application changes. Adding unavailable native features or changing incompatible firmware still requires a firmware upgrade.

### Create features with AI assistance

A computer-side AI assistant can generate an application from SDK documentation, which you then verify on PWKS2. Describe the interface and controls, provide the API documentation and examples, generate Python, check and deploy it, then iterate using device results. PWKS2 does not run an AI model internally or require an online AI service to execute applications.

For example, request a rotary counter with increment, reset and exit actions, together with the appui documentation. Do not provide real passwords or credentials. The [developer guide](../sdk/docs/DEVELOPER_GUIDE.md) includes a reusable prompt, complete counter source and deployment steps.

### Graphics, controls and external modules

The dedicated `appui` API provides text, pixels, lines, rectangles and bitmaps, plus F1/F2/F3, encoder rotation and encoder-press events. Applications control their pages without directly reconfiguring the system OLED or buttons.

External sensors and modules can use standard MicroPython GPIO, I²C, SPI and UART interfaces subject to board resource rules. System battery measurement owns ADC1, so generic ADC examples cannot be assumed compatible. Wiring and cleanup are covered in the [developer guide](../sdk/docs/DEVELOPER_GUIDE.md) and [external connector guide](../sdk/docs/EXTERNAL_HARDWARE.md).

### Application and clock showcase

| Content | Availability |
| --- | --- |
| TV, fan, audio, projector, lighting and other infrared tools | 14 entries in the independent IR application package, 13 categories and 836 power-code records; no longer bundled in the base SDK; install shared runtime and data too |
| Wi-Fi scanning | Single-file application distributed separately from the base SDK; scan once and browse results, distinct from saved-network configuration in system time settings or the website |
| Rotary graphics, read-only results and diagnostics | SDK `examples/`; copy selected entries before deployment, not installed automatically |
| Time-only and GPIO/I²C/SPI/UART clocks | Five examples installed through the website; bus templates need device-specific configuration |
| Mini games | No specific game with verifiable source is included in the checked SDK; graphics/input APIs support game development, while additional works need their own files and instructions |

The [application showcase](../sdk/docs/APP_SHOWCASE.md) lists actual files, dependencies and installation paths. Clock installation, replacement and removal are covered in section 5; clocks do not use the TF application directory.

## 8. System reference

![System menu](images/system-top.png)

System has six categories. F3 or encoder press opens an item; F1 returns one level and preserves selection.

| Category | Items |
| --- | --- |
| Display | OLED brightness: 1–10% in steps of 1, 10–100% in steps of 5; read-only Clock face information |
| Time | Manual; Wi-Fi sync; Display timezone |
| Security | Change PIN; Boot PIN; Auto lock; FIDO login |
| USB & Web | Web configuration; USB SD; USB Key; USB Serial; HID keyboard |
| Storage | Create secure storage |
| Device | Firmware version; USB FW Update |

![Display settings](images/system-display.png)
![Security settings](images/system-security.png)
![Storage and backups](images/system-storage.png)

Clock deletion and restoring defaults are web-only. Existing PIN, confirmation and safe-eject requirements remain.

Saved settings survive power cycles. Temporary authorizations and white LED levels are session state,
not persistent settings.

### Upgrading from v1.10.55 to v1.10.56

Unlock once with the correct PIN to clear the failure count. Save a unified encrypted backup and its eight-word passphrase. The count survives the upgrade, and a count of nine or more triggers key erasure on the first boot of the new firmware.

This upgrade adds the PIN journal partition. Open **System → Device → USB FW Update** to enter download mode, then use the [dedicated upgrade procedure](getting-started.en.md#upgrading-from-v11055-to-v11056) to check and migrate the old layout. If the device shows `PIN GUARD DATA ERROR`, preserve its flash and card data and use the same procedure to check the journal region.

### Time, time zone and Wi-Fi

![Manual time adjustment](images/time-manual.png)

In Manual, turn to edit a field and use center Next to cycle year/month/day/hour/minute/second.
Save writes the change; Back cancels. **RTC storage is UTC. Manual editing uses the display time zone;
the web time form uses UTC.** Display timezone ranges from UTC−12:00 to UTC+14:00 in 15-minute steps,
defaulting to UTC+9. It does not change TOTP's time base.

Wi-Fi sync does not scan. Store networks through management, leave management, then select a network.
`/sd/key/.wifi.json` takes priority; TF-root `/sd/time_sync.json` is used only when the preferred file is absent.
If both are absent, an English template can be created. Up to 24 networks are supported;
see [Wi-Fi configuration](../sdk/docs/WIFI_CONFIG.md).
Connection or NTP errors show a status; the service does not automatically try a different network.

### Boot entry modes

Button confirm: choose each digit by rotation, then press the primary button.
In the current firmware, clockwise normally decrements and counterclockwise increments, wrapping 0–9.
Reverse confirm: changing rotation direction confirms the current digit. The next digit starts one
step from the previous value in the new direction; unconfirmed positions display the same current value.
Both modes retain `*` and `[current digit]`. The PIN itself is unchanged.
PIN changes and management verification still use button confirmation.

### Keyboard layout and automatic locking

![Keyboard layout](images/hid-layout.png)

Match HID keyboard to the computer layout. Use English/half-width direct input on JIS.
FR Linux refers to the traditional Linux AZERTY mapping, not a UI language.
Mappings mainly cover ASCII and do not automatically type Chinese, Japanese or other Unicode text.

![Automatic locking](images/auto-lock.png)

Physical input resets the idle timer. Web management and running Playground jobs suspend it;
exit starts a fresh interval. Browsing the Playground file list still counts as idle time.
Writes and host-owned USB storage defer locking until a safe point. Expiry returns to the locked clock
and requires the PIN; the device does not forcibly disconnect an exported disk to lock.

## 9. Files, backup and restore

USB SD shows raw TF content. USB Key shows decrypted volume contents.
While exported, the device stops local access to the corresponding medium.
**Safely eject on the computer first** and wait for the device to return to Off.
Do not remove the card, change modes or cut power while the host is writing.

```text
TF card
├── scripts/                   Keyboard text files
├── playground/                Python programs
├── playground_data/           Application data
├── fonts/cjk/                 Optional CJK fonts
└── .secure/key.img            Fixed 64 MiB encrypted volume

Decrypted volume root shown by USB Key
├── password/                  Account text files and folders
├── totp/                      Native OTP records
├── fido/                      FIDO2 credentials
├── .wifi.json                 Wi-Fi configuration inside the encrypted volume
└── user_def                   Optional username presets
```

The current firmware does not use `password.img`; do not create it for normal use.
Old files are not automatically migrated. A hand-maintained UTF-8 account file has username on line 1,
password on line 2, OTP path or a blank line on line 3, and notes from line 4 onward.
See [account format](#9-files-backup-and-restore). Native `.otp` files also depend on device keys;
copying files from the decrypted volume is not a general cross-device migration method.

| Method | Restore boundary |
| --- | --- |
| Copy key.img through USB SD | Whole-volume snapshot using the original device keys, not a portable migration package |
| Copy files through USB Key | Useful for text accounts; native OTP/FIDO files retain key and format constraints |
| Unified encrypted backup | Accounts, linked TOTP, FIDO2 and notes; restore replaces all corresponding data |

The web Backup & restore page generates an eight-word random phrase and one `pwks2-backup.bin` file.
Save the phrase separately and check the confirmation before downloading. Restore requires the file,
the original eight words and F3 confirmation on the target device. Existing accounts, TOTP (including
orphaned records), FIDO2 and notes are replaced. Target Root, PIN, Wi-Fi and settings remain.
Neither a forgotten phrase nor a missing file can be recovered. OLED offers no backup transfer menu.
The page shows the current stage, processed items or bytes, and elapsed time. After a request timeout or page reload, resume within the same session to retrieve the result without exporting again.
See [Unified encrypted backup](#9-files-backup-and-restore).

## 10. Troubleshooting

| Symptom | Action |
| --- | --- |
| LOCKED / PIN DATA ERROR | Verify the security build profile and preserve NVS, TF files and backups; avoid arbitrary reinitialization |
| WRONG PIN / RETRY | Three wrong PINs block the current round. Nine consecutive failures across restarts erase internal keys. A correct PIN clears the count |
| PIN BLOCKED | Restart clears only the round block, not the persistent count; see [PIN erasure](#10-troubleshooting). This is a vendor policy |
| KEYS ERASED PIN 1234 | A new MasterKey and PIN 1234 were created. Unlock with `1234` to keep or rebuild the old volume, then restore a separate backup onto an empty volume |
| Key image cannot open | Choose Keep to preserve the image. Choose Rebuild if you have a backup and are ready for an empty volume |
| NO SD SPACE / CHECK KEY.NEW/OLD | Free another 64 MiB for the first message. For the second, back up and inspect any `.secure/key.new` or `.secure/key.old` left by an interruption |
| KEY… ERROR / BACK UP NOW | Key redundancy is degraded; back up when permitted and keep the original device |
| SD ERR / STORAGE REQUIRED | Check card, power and encrypted-volume readiness; eject any host disk first |
| EJECT HOST / USB SD BUSY | Safely eject on the computer and wait for Off |
| Incorrect TOTP | Correct UTC and verify secret, algorithm, digits and period; changing display time zone will not fix it |
| Management unavailable | Wait for the USB adapter, enter the HTTP address manually, check subnet conflicts and browser proxy settings |
| HTTP_ORIGIN | Open the form at http://192.168.7.1/ rather than a local file or another origin |
| Wrong HID symbols or missing text | Check both layouts, input method and focus; Unicode is outside current HID text support |
| Blank/question-mark CJK text | Install the matching TF font pack, check glyph coverage, and exit USB export |
| Stuck app | Wait for bounded hardware operations, try the interactive escape; a stuck VM may require restart |

There is no ordinary forgotten-PIN bypass. Changing a PIN normally preserves credentials;
erasing or recreating storage is not an equivalent operation.

![Default PIN message after internal keys are erased](images/pin-erased.png)

For all illustrations and representative error screens, see the [gallery](images/README.en.md).
For technical details, use the [documentation index](api-reference.en.md).
