# Changelog

[简体中文](CHANGELOG.md) | English

Only changes checked against the release materials are listed. Host validation
is distinct from on-device acceptance testing.

## Firmware v1.10.45

- USB and FIDO2 product identities use TORQNYA-S2.
- Model AAGUID `6cae9a33-3901-48c4-9279-cd7c08362f7e` is used in GetInfo and
  new-credential responses.
- Existing credentials, private keys, and PIN data are retained. Firmware does
  not rewrite records already registered at websites.

## Firmware v1.10.43

- Startup uses a 128×64 canvas with the cat scaled proportionally to 64×64 and centered.
- Normal initialization omits text; security initialization errors appear immediately.
- Existing blink timing and minimum successful-startup display time are preserved.

## Firmware v1.10.41–v1.10.42

- Backup failures retain the previous stage, progress, and safe error category.
- Account and linked-TOTP validation failures identify the item and rule without
  exposing passwords, secrets, or raw exceptions.

## SDK v2.4.0 release materials

- AI-assisted development, display/input APIs, external hardware guidance, and clock-face templates.
- Public repository layout with Hello World and four API topic indexes; firmware APIs are unchanged.
- Royalty-free SDK development permission, including commercial and closed-source apps.
- Chinese and English introductory documentation, SDK navigation, and hardware-file directories.
