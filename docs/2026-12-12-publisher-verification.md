# Publisher package verification for December 12, 2026

The [publisher refresh](https://github.com/ekim-pl/awesome-fm1/actions/runs/48964623153) downloaded the exact packages below, computed their SHA-256 digests, and validated their FWSC structure, CRCs, and embedded product IDs. The project records contain the digests and package sizes. Hardware installation was not tested.

| Release | Product ID | Publisher evidence |
| --- | --- | --- |
| [BlueVocoder 1.2](../projects/bluevocoder.json) | `FM-1_900` | [GitHub release v1.2](https://github.com/rev3rend/bluevocoder/releases/tag/v1.2), asset `864286231` |
| [Solinaesque 1.2](../projects/solinaesque.json) | `FM-1_900` | [GitHub release v1.2](https://github.com/rev3rend/solinaesque/releases/tag/v1.2), asset `868207916` |
| [SHRUB 2.17 beta](../projects/shrub.json) | `FM-1_901` | [Build metadata](https://shrub.audio/editor/build.json) reported commit `a49203c` and `dirty: true` before and after the download |

The bytes at the shared SHRUB download URL changed. The 2.02 record stays in the release history with its package marked unavailable.

The importer rejected OG Synth 3.0.0 after reading embedded product ID `FM-1_1313030000`. The catalog still recommends the previously reviewed 2.2.0 release.
