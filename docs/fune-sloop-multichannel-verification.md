# Fune and SLOOP Multichannel package verification

On 2026-12-19, the [FWSC inspector](../scripts/shrub.py) checked the container structure, header, file table and firmware CRCs for five packages downloaded from the authors’ GitHub releases. The downloaded sizes and SHA-256 values matched the GitHub asset metadata. The hashes also matched the checksum files published with each release.

| Firmware | File | GitHub asset ID | Observed product ID | Bytes | SHA-256 |
| --- | --- | --- | --- | --- | --- |
| Fune 0.0.3 Alpha | `fune-fm1.fwsc` | `806553066` | `FM-1_1300` | 612223 | `f08eb467cf37feac2f76f8dae7bb2ca4cc174344f37bb9ebf2de1cf746197fba` |
| Fune 0.0.3 Alpha | `fune-smk37-pro.fwsc` | `806553057` | `SMK-37 Pro_913` | 653202 | `0dfa5651de07dfe78fcc6520f0407150f2fcad362011d3b038ec20079526fa3e` |
| Fune 0.0.3 Alpha | `fune-smk37-elite.fwsc` | `806553070` | `SMK-37 Elite_913` | 653206 | `5639e786fdf1d7d6c139ac1bdfdde648c4405d7357b084b0ba404f6170a63c95` |
| SLOOP Multichannel 2.8.1 | `sloop-smk37.fwsc` | `684374577` | `SMK-37 Pro_900` | 651380 | `917409b0f4e6daacbdb7c3f4661a0168d28b77df05c09e9373559f4dea8371c6` |
| SLOOP Multichannel 2.8.1 | `sloop-smk37-elite.fwsc` | `684374580` | `SMK-37 Elite_900` | 651384 | `33b46fc0bb4b52979c90f1ae30f5e4fe0a1ecc12f0dc9add36c6719dd082cfad` |

The Fune release notes label FM-1 as beta and both SMK-37 builds as alpha. The author reports that the SMK-37 builds had yet to be tried on hardware. The catalog uses its beta flag for all three prerelease packages. [Fune release](https://github.com/hugelton/Fune/releases/tag/v0.0.3-alpha) · [Author checksums](https://github.com/hugelton/Fune/releases/download/v0.0.3-alpha/SHA256SUMS.txt)

The SLOOP Multichannel release notes report a hardware test on the Elite. The Pro build was published for that model and had yet to be tried on hardware by the author. The catalog uses the model-specific release assets. The separately inspected file at `docs/firmware/sloop-2.8.1.fwsc` identifies itself as `FM-1_900`. [SLOOP Multichannel release](https://github.com/MiloMeowzers/mewcoder-smk37/releases/tag/v2.8.1-smk37.1) · [Author checksums](https://github.com/MiloMeowzers/mewcoder-smk37/releases/download/v2.8.1-smk37.1/SHA256SUMS) · [Repository file](https://github.com/MiloMeowzers/mewcoder-smk37/blob/03f070c88446229a34a554a9066193eb783fa29e/docs/firmware/sloop-2.8.1.fwsc)

This review inspected packages on disk. Chip compatibility remains unknown for all five artifacts.
