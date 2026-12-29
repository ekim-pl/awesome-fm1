# SYNWAV package verification

The GitHub release asset `synwav-0.23.fwsc` is a beta for the M-VAVE FM-1. The repository's [verified import snapshot](../imports/verified.json) records the package size as 616707 bytes, the embedded product ID as `FM-1_6837002300`, and the SHA-256 as `ce5ff42f3fb989ef2b184a27365b2ac64783f0a933913ebc12bb238092998edd`. The [Firmware Hub snapshot](../tfh/catalog.json) records the same identity and lists GitHub asset ID `952577625` for release `v0.23`.

FM-1 Flasher uses the repository, release tag and asset ID to download the FWSC from GitHub. The catalog leaves `pkg` null for this lookup and omits the web installer link. [Publisher release](https://github.com/PSW5/synwav/releases/tag/v0.23)

On 2026-12-29, the downloaded asset matched the size, SHA-256 and product ID above and passed the FWSC structure and CRC checks. The shared FM-1 Flasher library parsed the main catalog, recognized SYNWAV as downloadable, validated the package and accepted its USB MIDI installation plan.

## Flash compatibility

FM-1 Flasher interprets `chip: "new"` as support for both the older Puya P25Q80 (`0x856014`) and the newer UC25HQ80 (`0xB36014`). The publisher lists both IDs in the [v0.23 manifest](https://github.com/PSW5/synwav/releases/download/v0.23/firmware.json). The [build script](https://github.com/PSW5/synwav/blob/v0.23/build.sh) pins a version of [fm1-base that accepts both IDs](https://github.com/charlesvestal/fm1-base/blob/f5a9d4f89765a285c2d32b9acdf99bae33dc76ec/device/fm1_flash_ok.h).

On 2026-12-29, the FWSC identified above booted and produced audio in response to key presses on both flash profiles in [fm1-emu 0.6.0](https://github.com/joakimeriksson/fm1-emu/releases/tag/v0.6.0). After a change to the sound setting, both profiles displayed `SAVE DONE`.

This release is an exception to the catalog's usual hardware evidence requirement. The rating relies on the publisher's declaration and emulator results. The [author reports matches on physical FM-1s](https://github.com/PSW5/synwav/tree/v0.23) without identifying their flash chips. Installation on each physical chip type remains unverified.
