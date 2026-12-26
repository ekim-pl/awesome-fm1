# fm1-dock 1.2.0 verification

The [release notes](https://github.com/joakimeriksson/fm1-dock/releases/tag/v1.2.0) and the [module manifest at the release tag](https://github.com/joakimeriksson/fm1-dock/blob/v1.2.0/docs/modules/modules.json) identify six new modules and twelve updates. Install or update the base firmware and manage modules from the [fm1-dock browser catalog](https://joakimeriksson.github.io/fm1-dock/#modules). Module availability and free space depend on the device and installed package. The publisher recommends adding BARK-EP first on Standard or Analog, or using the Empty package, because the module needs 260 KiB of contiguous space.

## New modules

| Module | Version in fm1-dock 1.2.0 | Author | Standalone FWSC |
| --- | --- | --- | --- |
| [KR-1](https://github.com/cmatsuoka/fm1-dock-module-kr-1) | 2 | Claudio Matsuoka | — |
| [BARK-EP](https://github.com/areichow/bark-ep) | 20261206.0 | Aaron Reichow | FM-1, SMK-37 Pro and Elite |
| [ROBOTIQUE](https://github.com/Santein/fm1-robotique/releases/tag/v3) | 3 | Santein | — |
| [HYP-1](https://rustypawz.github.io/fm1-HYP1/install/) | 1.5.83 | RedtailWorks | FM-1 |
| [XCHORD](https://xrcstrecords.github.io/fm1-xchord/) | 404 (module revision) | XRCST | FM-1, version 0.4.4 |
| [FREEVERB](https://github.com/Jeremy-MW/freeverb-fm1-dock) | 1 | Jeremy-MW | — |

A dash indicates a module installed through fm1-dock. Select FREEVERB under **OPTIONS → EFFECT** after adding it.

## Updated modules

| Module | Version or revision in fm1-dock 1.2.0 |
| --- | --- |
| OberVave | 4.0 |
| KLINGKLANG | 0.3.3 |
| ATEK303 | 1.6.1 |
| VARIA | 0.3.1 |
| B3 ORGAN | 0.8.1 |
| FMINI-1 | 2.6.0 |
| FoMni | 0.5.1 |
| AMB-1 | 1.3.3 |
| PROPHET | adca3a3 |
| FiMba-1 | 0.7.0 |
| S1Vave | 2.0.1 engine with fm1-dock preset fixes |
| ORRERY | 2.1.0 |

## Standalone package checks

The catalog's FWSC inspector checked each file's structure, CRC and product ID. SHA-256 and size matched GitHub release asset metadata or, for the HYP-1 publisher download, the [Firmware Hub snapshot](../tfh/catalog.json). The project records store the exact URLs, hashes and sizes. Hardware installation and flash-chip compatibility remain untested.

| Catalog entry | Release | Product ID | Publisher evidence |
| --- | --- | --- | --- |
| [ATEK303](../projects/atek303.json) | 1.6.1 | `FM-1_330010601` | [Release or installer](https://github.com/animatek/FM1-Animatek/releases/tag/atek303-v1.6.1) |
| [BARK-EP](../projects/bark-ep.json) | 20261206.0 | `FM-1_1968` | [Release or installer](https://github.com/areichow/bark-ep/releases/tag/v20261206.0) |
| [BARK-EP (SMK-37 Elite)](../projects/bark-ep-smk37-elite.json) | 20261206.0 | `SMK-37 Elite_1968` | [Release or installer](https://github.com/areichow/bark-ep/releases/tag/v20261206.0) |
| [BARK-EP (SMK-37 Pro)](../projects/bark-ep-smk37-pro.json) | 20261206.0 | `SMK-37 Pro_1968` | [Release or installer](https://github.com/areichow/bark-ep/releases/tag/v20261206.0) |
| [fm1-dock](../projects/fm1-dock.json) | 1.2.0 | `FM-1_921` | [Release or installer](https://github.com/joakimeriksson/fm1-dock/releases/tag/v1.2.0) |
| [fm1-dock (SMK-37 Elite)](../projects/fm1-dock-smk37-elite.json) | 1.2.0 | `SMK-37 Elite_921` | [Release or installer](https://github.com/joakimeriksson/fm1-dock/releases/tag/v1.2.0) |
| [fm1-dock (SMK-37 Pro)](../projects/fm1-dock-smk37-pro.json) | 1.2.0 | `SMK-37 Pro_921` | [Release or installer](https://github.com/joakimeriksson/fm1-dock/releases/tag/v1.2.0) |
| [HYP-1](../projects/hyp-1.json) | 1.5.83 | `FM-1_7010583` | [Release or installer](https://rustypawz.github.io/fm1-HYP1/install/) |
| [OberVave](../projects/obervave.json) | 4.0 | `FM-1_9540` | [Release or installer](https://github.com/zvenson/obervave/releases/tag/v4.0) |
| [OberVave (SMK-37 Elite)](../projects/obervave-smk37-elite.json) | 4.0 | `SMK-37 Elite_9540` | [Release or installer](https://github.com/zvenson/obervave/releases/tag/v4.0) |
| [OberVave (SMK-37 Pro)](../projects/obervave-smk37-pro.json) | 4.0 | `SMK-37 Pro_9540` | [Release or installer](https://github.com/zvenson/obervave/releases/tag/v4.0) |
| [setBfree B3 Organ](../projects/setbfree-fm1.json) | 0.8.1 | `FM-1_953` | [Release or installer](https://github.com/R-Jeb/setBfree-fm1/releases/tag/v0.8.1) |
| [setBfree B3 Organ (SMK-37 Elite)](../projects/setbfree-fm1-smk37-elite.json) | 0.8.1 | `SMK-37 Elite_953` | [Release or installer](https://github.com/R-Jeb/setBfree-fm1/releases/tag/v0.8.1) |
| [setBfree B3 Organ (SMK-37 Pro)](../projects/setbfree-fm1-smk37-pro.json) | 0.8.1 | `SMK-37 Pro_953` | [Release or installer](https://github.com/R-Jeb/setBfree-fm1/releases/tag/v0.8.1) |
| [XCHORD](../projects/xchord.json) | 0.4.4 | `FM-1_45100404` | [Release or installer](https://github.com/xrcstrecords/fm1-xchord/releases/tag/v0.4.4) |
