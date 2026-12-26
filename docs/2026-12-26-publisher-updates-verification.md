# Publisher update verification for December 26, 2026

The publisher importer validated the downloaded FWSC packages for structure, CRC and product ID. Project records store the inspected size and SHA-256, with GitHub asset IDs for tagged release downloads. Hardware and flash-chip compatibility for these packages remain unverified by Awesome FM-1.

| Project | Previous release | Reviewed release | Product ID | Publisher evidence |
| --- | --- | --- | --- | --- |
| FM-1+VA | 102 | 103 | `FM-1_103` | [Installer](https://baudgirl.com/work/FM-1+VA/install) |
| SMK-37+VA | 102 | 103 | `SMK-37+VA_103` | [Installer](https://baudgirl.com/work/SMK-37+VA/install) |
| Blue Vocoder | 1.5 | 1.6 | `FM-1_900` | [Release](https://github.com/rev3rend/bluevocoder/releases/tag/v1.6) |
| DCO-2 | 1.0.0 | 1.1.0 | `FM-1_2502010100` | [Release](https://github.com/fredconte-code/dco-2/releases/tag/v1.1.0) |
| EXS/MT4 | 1.0-p7728 | 1.0-p7731 | `FM-1_931` | [Installer](https://exsiderurgica.github.io/turing-groovebox-site/mt4/) |
| Looching 2026 | 1.0 | 1.1 | `FM-1_900` | [Release](https://github.com/rev3rend/looching2026/releases/tag/v1.1) |
| OG Synth | 3.2.0 | 3.3.0 | `FM-1_1313030300` | [Release](https://github.com/mikejohnsonbeats/OG-Synth-source/releases/tag/v3.3.0) |
| Percolator | 1.0 | 1.1 | `FM-1_900` | [Release](https://github.com/rev3rend/percolator/releases/tag/v1.1) |
| SHRUB | 2.17 | 2.73 | `FM-1_901` | [Build metadata](https://shrub.audio/editor/build.json) |
| Solinaesque | 1.2 | 1.3 | `FM-1_900` | [Release](https://github.com/rev3rend/solinaesque/releases/tag/v1.3) |
| SUM-1 | 0.10.0 | 0.13.1 | `FM-1_8915` | [Release](https://github.com/grownseed/sum-1/releases/tag/v0.13.1) |
| Wavegrains | 1.0 | 1.2 | `FM-1_900` | [Release](https://github.com/rev3rend/wavegrains/releases/tag/v1.2) |

DCO-2 1.1.0 changes the embedded product ID from `FM-1_2502010000` to `FM-1_2502010100`. The downloaded FWSC matched the publisher's SHA-256, `afac044751235a16cd895afd40b8687b84176e35bb8f9c6b10b6ad9aa69a98ee`. The publisher configuration pins this product ID and hash for `v1.1.0`. DCO-2 uses the player's own Alpha Juno-2 OS ROM. [Release checksums](https://github.com/fredconte-code/dco-2/releases/download/v1.1.0/SHA256SUMS) · [Publisher manifest](https://github.com/fredconte-code/dco-2/releases/download/v1.1.0/firmware.json)
