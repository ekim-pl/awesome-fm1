# DanZai firmware verification

Inspected on 6 December 2026 using the [DanZai firmware directory](https://danzaimusic.com/firmware/) and its linked installers.

## BANG BANG 1.2.1

The [publisher installer](https://danzaimusic.com/firmware/bangbang/install/) points to two FWSC packages. Both pass the repository's FWSC header, file table, firmware and loader CRC checks. Both are 610,090 bytes and identify as `FM-1_900`.

| Installer option | SHA-256 |
| --- | --- |
| [THE PUPPET](https://danzaimusic.com/firmware/bangbang/install/files/bangbang-fm1-1.2.1.fwsc) | `3980de26b60a25d5f07c835ea9f1e7c37dd1ecd7b68c62a3b3d53bd1f88b6380` |
| [THE CREW](https://danzaimusic.com/firmware/bangbang/install/files/bangbang-fm1-1.2.1-crew.fwsc) | `30d4c35a1292660703ae87acf9712cb47b7e47e0f250bc4dd6443358345cc6bb` |

THE PUPPET is the publisher's default and the legacy catalog recommendation. The browser installer also writes the robot vocal sample from a separate BBDATA file after flashing. Use DanZai's installer for that step. Hardware installation and chip compatibility remain unverified for both FWSC hashes.

## Browser installation

The [SAMPLA](https://danzaimusic.com/firmware/sampla/), [SUPER16](https://danzaimusic.com/firmware/super16/), [STEPPA](https://danzaimusic.com/firmware/steppa/) and [INTREPID](https://danzaimusic.com/firmware/intrepid/) installers embed their firmware in HTML. Their catalog entries include the installer link and the verified embedded FWSC identity. The direct package field is null. SUPER16 also installs a separate sound bank through its browser installer.

The following packages were decoded from the official installers without executing their JavaScript. Each passed the same FWSC checks as BANG BANG. The SAMPLA, STEPPA and SUPER16 hashes also match the hashes embedded in their installers. INTREPID's installer metadata has no SHA-256 field.

| Installer | Embedded package | Product | Bytes | SHA-256 |
| --- | --- | --- | ---: | --- |
| [SAMPLA 1.6](https://danzaimusic.com/firmware/sampla/SAMPLA-1.6-Installer.html) | `FW_B64` | `FM-1_987` | 612,225 | `7fb613e3db2a54ef2e20e3357120483e7edb23cce323feb128a84f4a1c33d855` |
| [STEPPA 1.0.1](https://danzaimusic.com/firmware/steppa/install/) | `fw-data` | `FM-1_96010001` | 614,938 | `00c4b2f4d4598601fcf00efda101e607ac162c3aed579e58a7a7e62c4221923a` |
| [INTREPID 1.0.1](https://danzaimusic.com/firmware/intrepid/INTREPID-1.0.1-Installer.html) | `meta.pkg` | `FM-1_89010001` | 616,099 | `d3d283d23f07aa2a11d3c121b081c1cc7bddd1767cd04ab10bc28e1f89369b4d` |
| [SUPER16 1.0.2](https://danzaimusic.com/firmware/super16/SUPER16-1.0.2-Installer.html) | `fw-data` | `FM-1_86010002` | 614,938 | `4fcf3f1ca0523c148baad7834b16fa2ad3c9db5ba3beb40d8cb48465d3205e07` |

Hardware installation and chip compatibility remain unverified for these hashes.

## FM-AI 1.0

On 17 December 2026, the package embedded in the [official browser installer](https://danzaimusic.com/firmware/fm-ai/install/) was decoded from the `fw-data` field. It passed the FWSC header, file table, firmware and loader CRC checks. The product ID is `FM-1_93010000` and the package is 614,938 bytes. Its SHA-256 matches the installer metadata at `15a4338d695a514e765bc0baaa5ea538b9f65cf97aa749fa217fbecde39d42de`.

The catalog links to the browser installer. The installer also embeds official V15 for recovery. Hardware installation and chip compatibility remain unverified for FM-AI.
