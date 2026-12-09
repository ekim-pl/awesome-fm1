# Rhythmer and JAZZY package verification

On 2026-12-06, we downloaded the six FWSC release assets for the M-VAVE FM-1 from the publisher’s GitHub Releases. Each file matched the byte count and SHA-256 digest in the GitHub Releases API. The repository’s FWSC inspector checked package structure and CRC and read the encoded product IDs below.

| Project | Release | GitHub asset ID | Product |
| --- | --- | --- | --- |
| Rhythmer | [v0.1.0-beta.1](https://github.com/jazzyrhythmer/rhythmer/releases/tag/v0.1.0-beta.1) | 717188190 | `FM-1_748001` |
| Rhythmer | [v0.1.0-beta.2](https://github.com/jazzyrhythmer/rhythmer/releases/tag/v0.1.0-beta.2) | 717760803 | `FM-1_748001` |
| Rhythmer | [v0.1.1-beta3](https://github.com/jazzyrhythmer/rhythmer/releases/tag/v0.1.1-beta3) | 723111726 | `FM-1_748005` |
| Rhythmer | [v0.1.1-beta3-build.20261108.2](https://github.com/jazzyrhythmer/rhythmer/releases/tag/v0.1.1-beta3-build.20261108.2) | 721142218 | `FM-1_748005` |
| Rhythmer | [v0.1.2-dev1](https://github.com/jazzyrhythmer/rhythmer/releases/tag/v0.1.2-dev1) | 727121656 | `FM-1_748023` |
| JAZZY | [v0.1.0-beta.1](https://github.com/jazzyrhythmer/jazzy/releases/tag/v0.1.0-beta.1) | 725861706 | `FM-1_900` |

The standalone and combined catalogs select the most recent release with an attached FWSC for each project. GitHub marks all six releases as prereleases, so the catalogs use the beta channel. The newer JAZZY tag links to a download on the publisher’s site and has no GitHub release assets. The Rhythmer RP2040 Zero recovery release contains a recovery kit.

This review covered package files only. Installation on physical hardware and legacy-chip compatibility remain unverified. The exact URLs, byte counts and SHA-256 digests are recorded in the [Rhythmer project record](../projects/rhythmer.json) and the [JAZZY project record](../projects/jazzy.json).

On 2026-12-09 the publisher provided a GitHub release asset for [JAZZY beta.2](https://github.com/jazzyrhythmer/jazzy/releases/tag/v0.1.0-beta.2). Its SHA-256 and size matched GitHub’s metadata, and the FWSC structure and CRC checks passed. Its encoded identity matches the publisher’s release notes (`FM-1_47592900`). The Rhythmer dev1 asset was renamed to `Rhythmer-v0.1.2-dev1.fwsc` with the same asset ID, size and digest.
