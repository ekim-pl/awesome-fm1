# SOL-1 release verification

## 0.3.6

The 616,895-byte [FWSC asset](https://api.github.com/repos/ekim-pl/solfeggio-fm1/releases/assets/943379487) matched the publisher's checksum and the GitHub asset digest. FWSC structure and CRC checks passed for product `FM-1_529000306`. The SHA-256 is `9ccbe790516e18102f94eb655786c64869d3b4c22d61938f8e4f4d6acf6dcebc`.

The publisher's [release workflow](https://github.com/ekim-pl/solfeggio-fm1/actions/runs/51866006309) built and validated the stable package. The catalog records flash-chip compatibility as unknown for this release.

## 0.3.4

The [stable GitHub release](https://github.com/ekim-pl/solfeggio-fm1/releases/tag/v0.3.4) publishes build `3FB98CF0`. On 2026-12-25, the 616,895-byte [FWSC asset](https://api.github.com/repos/ekim-pl/solfeggio-fm1/releases/assets/943088837) matched the publisher's checksum and GitHub asset digest. FWSC structure and CRC checks passed and reported product `FM-1_529000304`. The package SHA-256 is `d3849c1943723250ba574ad841f5fa70ccd80a1e3db11d651f327e3b9f58aba1`.

The publisher booted the stable package on two emulated flash profiles. Its [physical tests](https://github.com/ekim-pl/solfeggio-fm1/blob/v0.3.4/docs/validation.md) used a development build on one B36014 unit. The catalog records chip compatibility as unknown for the stable package.
