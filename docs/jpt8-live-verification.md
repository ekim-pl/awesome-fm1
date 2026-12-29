# JPT-8 Live v1.8-L1

[JPT-8 Live](https://github.com/ekim-pl/awesome-fm1/releases/tag/jpt8-live-v1.8-L1) is an unofficial modification of [JPT-8 v1.8 by Fabio Lopes Music (FLM Firmware Lab)](https://github.com/fabiolopesmusic/JPT-8/releases/tag/v1.8). It adds USB MIDI commands to read and edit the selected part of the current patch. The [original JPT-8 packages](flm-firmware-lab-verification.md#jpt-8) remain available separately.

## Installation

**Experimental firmware, tested in simulation only.** Chip compatibility is unknown. Back up the keyboard and export the USER bank before switching firmware. Changing firmware can erase user data and settings.

1. Start from the original V016 for your keyboard. If you have a custom synth installed, first restore V016 with M-UPGRADE.
2. In an Android FM-1 Flasher build with JPT-8 Live support, refresh Awesome FM-1. Choose **JPT-8 Live** for your exact model, download the package and install it over USB. Neither package supports MKE-P37.
3. Select a patch and part on the keyboard. Close WRITE and COMPARE and open **Banks → JPT-8 → Live control** in the app. Changes are temporary until you use WRITE on the keyboard.

## Package verification

On 2026-12-29 we downloaded both public release assets, checked their FWSC structure, CRCs and product identifiers, and compared the files byte for byte with the local builds. Sizes and SHA-256 values match GitHub release metadata and the hashes accepted by the Live-enabled Flasher.

| Catalog | Product | Bytes | SHA-256 |
| --- | --- | ---: | --- |
| [Pro](../catalogs/jpt-8-live-smk37-pro.json) | `SMK-37 Pro_900` | 651202 | `5afca4a7339f7d6d50a4c9c5731b51da76c488f4710a5e1ff6f17b9bcecaae38` |
| [Elite](../catalogs/jpt-8-live-smk37-elite.json) | `SMK-37 Elite_900` | 651206 | `c05e123355057d6a738eba61306f5800db567703d69c69b02e1054fb9ad6682d` |

The [GPL-3.0-only source archive](https://github.com/ekim-pl/awesome-fm1/releases/download/jpt8-live-v1.8-L1/jpt8-live-v1.8-L1-source.zip) contains the modified source, patch, licensing notices, build instructions and simulator test. [SHA256SUMS](https://github.com/ekim-pl/awesome-fm1/releases/download/jpt8-live-v1.8-L1/SHA256SUMS) covers both FWSC files and the source archive.
