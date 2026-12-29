# KMEN for M-VAVE FM-1

[KMEN](https://kmen.app/) is an eight-track groovebox by spiralshawty, released under MPL-2.0. The [publisher's update history](https://kmen.app/updates.html) lists 1.13 after 1.0. The recommended GitHub release is v1.0-1.13, shown in the device settings as KMEN 1.0 / 1.13.

On 2026-12-29, both GitHub release packages passed FWSC structure and CRC checks. Each reported product ID FM-1_236900 and measured 616,895 bytes. The computed SHA-256 values matched the GitHub asset digests.

| Release | SHA-256 |
| --- | --- |
| [v1.0-1.13](https://github.com/oliverstej-ux/kmen-fm1/releases/tag/v1.0-1.13) | 69cb5eb5ea1325f9f7e84b7d43abd13d8fac598d19248c701d3459921882e93a |
| [v1.0](https://github.com/oliverstej-ux/kmen-fm1/releases/tag/v1.0) | cf3dfbda7f686e9db1bea8e13618e884e110ab153898ff0fa0c6a99fd38711e8 |

## FM-1 Flasher

The main catalog keeps the original `mutant-kmen-fm1` ID. The `pkg` field links directly to the v1.0-1.13 FWSC on GitHub. FM-1 Flasher can download and install it over USB MIDI. The publisher recommends a full flash backup because KMEN can overwrite data saved by other firmware. [Installation instructions](https://github.com/oliverstej-ux/kmen-fm1/tree/v1.0-1.13#install)

On 2026-12-29, the Android and shared FM-1 Flasher parsers each found one KMEN entry in the main catalog. The Android network client downloaded the FWSC directly. The package passed the Flasher's SHA-256, product and MIDI plan checks. The installation policy accepted the normal path from FM-1 V15 and V16 for both flash profiles without forcing installation.

The publisher identifies both the Puya P25Q80 (`0x856014`) and UC25HQ80 (`0xB36014`) as supported. The [flash check in this release](https://github.com/oliverstej-ux/kmen-fm1/blob/v1.0-1.13/base/device/fm1_flash_ok.h) accepts both IDs.

On 2026-12-29, the v1.0-1.13 package listed above booted on both flash profiles in [fm1-emu 0.6.0](https://github.com/joakimeriksson/fm1-emu/releases/tag/v0.6.0). On each profile, PLAY produced audio and pressing SAVE twice displayed `SAVED SECRET KING` in slot 1.

As an exception to the usual hardware evidence requirement, the catalog records support for both chips (`chip: "new"`) for this exact package based on the publisher's declaration, release code and emulator results. Physical installation remains untested.
