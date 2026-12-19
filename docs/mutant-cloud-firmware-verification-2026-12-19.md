# Mutant Cloud firmware verification

On 2026-12-19, the [Mutant Cloud index](https://mutant.cloud/catalog.json) identified these publisher releases. The downloaded packages matched the index sizes and SHA-256 digests and the GitHub asset metadata. The [FWSC inspector](../scripts/shrub.py) validated the package structure and CRCs and returned the product IDs below.

| Firmware | Publisher release | Asset ID | Product ID |
| --- | --- | --- | --- |
| [GRANULAR-1](../projects/granular-1.json) | [v1.0](https://github.com/psharp5/granular-1/releases/tag/v1.0) | `904030374` | `FM-1_00000005` |
| [Remanence](../projects/remanence.json) | [v0.0.1](https://github.com/jaak-stjaaques/Remanence/releases/tag/v0.0.1) | `903253890` | `FM-1_736218` |
| [Remanence (SMK-37 Pro)](../projects/remanence-smk37-pro.json) | [v0.0.1](https://github.com/jaak-stjaaques/Remanence/releases/tag/v0.0.1) | `903253891` | `SMK-37 Pro_990` |
| [Remanence (SMK-37 Elite)](../projects/remanence-smk37-elite.json) | [v0.0.1](https://github.com/jaak-stjaaques/Remanence/releases/tag/v0.0.1) | `903253888` | `SMK-37 Elite_990` |
| [setBfree B3 Organ](../projects/setbfree-fm1.json) | [v0.8](https://github.com/R-Jeb/setBfree-fm1/releases/tag/v0.8) | `904850372` | `FM-1_953` |
| [setBfree B3 Organ (SMK-37 Pro)](../projects/setbfree-fm1-smk37-pro.json) | [v0.8](https://github.com/R-Jeb/setBfree-fm1/releases/tag/v0.8) | `904850370` | `SMK-37 Pro_953` |
| [setBfree B3 Organ (SMK-37 Elite)](../projects/setbfree-fm1-smk37-elite.json) | [v0.8](https://github.com/R-Jeb/setBfree-fm1/releases/tag/v0.8) | `904850369` | `SMK-37 Elite_953` |
| [LOOM-8](../projects/loom-8.json) | [v0.40](https://github.com/charlesvestal/fm1-loom/releases/tag/v0.40) | `905666492` | `FM-1_10004000` |
| [LOOM-8 (Card)](../projects/loom-8-card.json) | [v0.40](https://github.com/charlesvestal/fm1-loom/releases/tag/v0.40) | `905666495` | `FM-1_16004000` |
| [LIVEnPERF Yei Edition (SMK-37 Pro)](../projects/livenperf-yei-smk37-pro.json) | [v0.2](https://github.com/jimmhyaraya/livenperf-yei/releases/tag/v0.2) | `903802184` | `SMK-37 Pro_568020` |
| [LIVEnPERF Yei Edition (SMK-37 Elite)](../projects/livenperf-yei-smk37-elite.json) | [v0.2](https://github.com/jimmhyaraya/livenperf-yei/releases/tag/v0.2) | `903802189` | `SMK-37 Elite_568020` |

This review inspected packages. The publisher reports testing LIVEnPERF Yei 0.2 on an SMK-37 Elite and describes the Pro build as untested on hardware. Chip-variant compatibility was not verified during this review.
