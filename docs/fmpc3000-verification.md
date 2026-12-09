# FMPC3000 verification evidence

On 2026-12-09, both FWSC packages from the [publisher's 0.1.0 release](https://github.com/jazzyrhythmer/fmpc3000/releases/tag/drum-v0.1.0) matched their GitHub asset metadata.

| Variant | GitHub asset ID | Bytes | SHA-256 |
| --- | --- | --- | --- |
| Standard | 857126792 | 609649 | `db0f9aa95c7339be38d2f86c0ac36bb5399c8b8c56e4521d10040edf0f13f00a` |
| Bluetooth MIDI | 857126901 | 609649 | `f249e50c8bfc5a3f34e2b6d538e9e1b08117ae42d46462cd4714e148dd444496` |

The [FWSC inspector](../scripts/shrub.py) validated the structure and CRCs of both packages and returned product ID `FM-1_3000` for each. The [project record](../projects/fmpc3000.json) selects the standard package for the combined and standalone catalogs. The publisher's installer labels Bluetooth MIDI experimental and offers that build as an alternate package.

Hardware installation remains untested. Compatibility with old and new chip variants is unknown for both packages.
