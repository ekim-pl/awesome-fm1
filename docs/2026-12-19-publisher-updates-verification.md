# Publisher update verification for December 19, 2026

The downloaded packages matched the GitHub release assets and the [Mutant Cloud index](https://mutant.cloud/catalog.json) by size and SHA-256. GitHub asset metadata was checked again after download. The [FWSC inspector](../scripts/shrub.py) validated the structure, CRCs, and product IDs.

| Release | Variant | GitHub asset ID | Product ID |
| --- | --- | --- | --- |
| [OG Synth 3.2.0](https://github.com/mikejohnsonbeats/OG-Synth-source/releases/tag/v3.2.0) | default | `896713010` | `FM-1_1313030200` |
| [Blue Vocoder 1.5](https://github.com/rev3rend/bluevocoder/releases/tag/v1.5) | default | `896441644` | `FM-1_900` |
| [ChoralRoot 0.47](https://github.com/Quixotic7/ChoralRootFM1/releases/tag/v0.47) | default | `887589330` | `FM-1_920` |
| [ChoralRoot 0.47](https://github.com/Quixotic7/ChoralRootFM1/releases/tag/v0.47) | single-core | `887589326` | `FM-1_920` |

OG Synth 3.2.0 changes the embedded product ID from `FM-1_1313020200` to `FM-1_1313030200`. The publisher configuration records that ID together with the verified SHA-256.

ChoralRoot 0.47 keeps the default package as the recommendation. The single-core build is available in the versioned project record.

Hardware installation and chip-variant compatibility remain unverified.
