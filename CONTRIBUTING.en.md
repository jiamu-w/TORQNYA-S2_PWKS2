# Contributing and feedback

[简体中文](CONTRIBUTING.md) | English

Documentation corrections, reproducible bug reports, and app examples are welcome.
This repository covers product documentation and the SDK. Main firmware sources
remain private.

## Report a problem

Include hardware revision, firmware/SDK versions, steps, expected results, and
actual behavior. For hardware issues, include the module model, wiring, power,
and protocol. Use synthetic data and sanitized logs only.

Do not submit real PINs, account passwords, TOTP secrets, FIDO private keys,
eight-word backup passphrases, backup files, or `key.img`.

## Develop and validate

```sh
python3 sdk/tools/verify.py
```

Before submitting an example, check first and repeated runs, F1/CLOSED exit,
exceptions, and resource cleanup. Syntax and mock tests do not replace real
display, peripheral, or wireless tests. Record tested conditions and untested
behavior. Prefer existing MicroPython APIs over duplicate wrappers.

## Documentation and APIs

Update existing topics where possible. Check function names, positional
arguments, return values, and exit behavior. Keep Chinese and English versions
consistent. `sdk/api/*.pyi` files are type hints; the four topic `.py` files are
reference indexes, not new device modules. Do not present internal credential
services or unimplemented interfaces as public APIs.

Use synthetic data in images, preserve their original dimensions, and retain
the established cat character.

## Rights and inclusion

Confirm that you have the right to contribute the material. Identify third-party
sources, licenses, and modifications. Contributions are intended for inclusion
under this repository's SDK license or their explicitly stated license; disclose
different terms when submitting. Existing third-party terms cannot be replaced
by removing notices or changing this repository's license.
