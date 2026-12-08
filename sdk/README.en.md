# PWKS2 Playground SDK

[简体中文](README.md) | English

**SDK v2.4.0** · Minimum firmware contract: **v1.10.33** · Paired firmware:
v1.10.56 · MicroPython v1.29.0.

Use and modify the project-owned SDK royalty-free to develop and publish
commercial or noncommercial apps, including closed-source apps. See the
[SDK license](docs/LICENSE.en.md).

## Your first app

From this SDK directory, whether named `sdk/` or `playground/`:

```sh
cp examples/hello_world.py sdcard/playground/hello_world.py
python3 tools/verify.py
python3 tools/deploy.py /run/media/USER/CARD --dry-run
python3 tools/deploy.py /run/media/USER/CARD
```

Replace the destination with the mounted raw TF card root. After USB SD transfer,
safely eject the disk and wait for the device to mount it locally. Run Hello World
from Playground; F1 exits. Ordinary Python apps require no firmware recompilation
or flashing.

## Contents

| Path | Purpose |
| --- | --- |
| `api/*.pyi` | Editor/AI type hints for actual firmware modules; not deployed |
| `api/display.py`, `network.py`, `password_manager.py`, `totp.py` | Topic indexes; not additional firmware modules and not deployed |
| `examples/` | Ten basic, interactive, diagnostic, and clock-face examples |
| `docs/` | Development contracts and guides |
| `sdcard/` | App/data deployment template; no full apps preinstalled |
| `lib/` | Matching source of the frozen `wifi_frames` module; not deployed by the tool |
| `tools/`, `tests/` | Host deployment, verification, and packaging; not deployed |

Draw with `import appui`; use native MicroPython networking with `import network`.
Do not put the reference `api/` directory on the device's `sys.path`: its
`network.py` would shadow the native module. The SDK does not expose credential
CRUD, TOTP secret access, or direct TOTP generation to scripts.

Start with the [English documentation index](docs/README.en.md),
[development guide](docs/PLAYGROUND_GUIDE.en.md),
[API overview](docs/API_REFERENCE.en.md), and [example index](examples/README.en.md).
Detailed original firmware, drawing, clock-face, and hardware contracts remain
available in Chinese and are identified as such in the index.

## Lifecycle and distribution

Run trusted code only. Handle CLOSED/F1 and exceptions; release resources acquired
by your app. Apps share the system VM and storage. Interactive apps pause
background FIDO2. Host verification needs additional on-device testing.

SDK development permission covers project-owned basic examples and does not
require your apps to be open source. Preserve third-party notices. This SDK can
be copied and packaged independently:

```sh
python3 tools/package.py
python3 tools/package.py --check
```

The ZIP keeps `playground/` as its root directory. The release layout adds topic
indexes, Hello World, licensing, and English introductory guides without changing
firmware APIs.
