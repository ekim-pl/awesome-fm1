# FM-8K and JT-80x0 package verification

On 2026-12-26, the repository's FWSC inspector verified package structure, CRCs and product IDs for both FM-1 packages. Hardware compatibility remains unknown.

## FM-8K

Marc Nelson's browser installer contains revision 46, a prerelease. The author reports that this build has yet to be confirmed on an FM-1. Revisions 47 through 51 are source releases. The installer displays the SDK's internal V14 label. [Publisher documentation](https://github.com/TheUnlovedKid/fm1-fm8k-firmware#browser-installer-one-page-install)

The downloaded installer HTML and its embedded FM-8K package matched the publisher's SHA-256 values.

| File | Product | Bytes | SHA-256 |
|---|---|---:|---|
| Installer HTML | | 2458654 | `4d5f18e0e5f166a994fec9622b61b10a523c1b5ca49bae645c657fa0be1465a5` |
| Embedded FWSC | `FM-1_8000014` | 471604 | `e771fbef822ccebf929c1b106d59ef945a45023fc6e7460d1d19f34b7f1d9a88` |

## JT-80x0

The FM-1 asset `jt80x0-4.5.fwsc` (GitHub asset ID `924179817`) reported product `FM-1_968085`. Its 612394 bytes matched GitHub's SHA-256 digest `3a73006169917d09eabe66dd1e6ffba6808da36ff0d41b2717fc243f6cf7a609`. The legacy-named `mvance-4.5.fwsc` in the same release has the same size and digest in GitHub's asset metadata. [Publisher release](https://github.com/bk40-home/M-vance/releases/tag/v4.5)
