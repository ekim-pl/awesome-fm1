# ChoralRoot verification evidence

See the [reviewed project record](../projects/choralroot.json) for the current recommendation and the [migration report](migration-rollout.md#wyniki-lokalne-z-4-grudnia-2026) for the December 4 package checks of 0.46. The observations below record earlier checks.

Observed on 2026-11-16T13:26:18Z.

- Publisher release: <https://github.com/Quixotic7/ChoralRootFM1/releases/tag/v0.41>.
- Package: <https://github.com/Quixotic7/ChoralRootFM1/releases/download/v0.41/choralroot-0.41.fwsc> (GitHub asset ID 738712692).
- Size: 676628 bytes; SHA-256: `8da570760712796eef54aa840f7acdaaf5fc5939bb8d46e8432efd1cd1ce0652`.
- Package identity marker: `FM-1_920`, decoded from the downloaded package header. This is not a unique project identifier.
- `chip` is unknown: no hardware compatibility or installation test was performed. Package structure and CRCs were not independently validated.
- The release also provides a single-core package; this entry uses the default package. Its published SHA256SUMS matches the downloaded bytes.
