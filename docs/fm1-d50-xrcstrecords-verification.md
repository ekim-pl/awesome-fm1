# fm1-d50 (xrcstrecords) verification

On 2026-12-19, the [publisher's v1.0 release](https://github.com/xrcstrecords/fm1-d50/releases/tag/v1.0) provided `d50-1.0.fwsc` as GitHub asset `886436058`. The release identifies this build as a fork of [mwedmark/fm1-d50](https://github.com/mwedmark/fm1-d50).

- The downloaded package was 333475 bytes. Its SHA-256, `81c0f48741b259626b498c01da8c9d404b8aebe4e91c82b635eab41943bbf0bb`, matched the [GitHub release metadata](https://api.github.com/repos/xrcstrecords/fm1-d50/releases/tags/v1.0).
- The [FWSC inspector](../scripts/shrub.py) validated the package structure and CRCs and returned product ID `FM-1_50010000`.
- The [publisher's installer](https://xrcstrecords.github.io/fm1-d50/install/) requires a separate, user-supplied D-50 data file (`.fmd5`). Hardware installation and chip-variant compatibility remain unverified.
