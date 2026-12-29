# SYNWAV package verification

The GitHub release asset `synwav-0.23.fwsc` is a beta for the M-VAVE FM-1. The repository's [verified import snapshot](../imports/verified.json) records the package size as 616707 bytes, the embedded product ID as `FM-1_6837002300`, and the SHA-256 as `ce5ff42f3fb989ef2b184a27365b2ac64783f0a933913ebc12bb238092998edd`. The [Firmware Hub snapshot](../tfh/catalog.json) records the same identity and lists GitHub asset ID `952577625` for release `v0.23`.

FM-1 Flasher uses the repository, release tag and asset ID to download the FWSC from GitHub. The catalog leaves `pkg` null for this lookup and omits the web installer link. [Publisher release](https://github.com/PSW5/synwav/releases/tag/v0.23)

On 2026-12-29, the downloaded asset matched the size, SHA-256 and product ID above and passed the FWSC structure and CRC checks. The shared FM-1 Flasher library parsed the main catalog, recognized SYNWAV as downloadable, validated the package and accepted its USB MIDI installation plan. Hardware installation and flash chip compatibility remain unverified.
