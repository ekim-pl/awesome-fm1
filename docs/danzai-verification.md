# DanZai firmware verification

Packages were identified through the [DanZai firmware directory](https://danzaimusic.com/firmware/) and its linked installers.

## BANG BANG 2.0.3

On 28 December 2026 UTC, the [publisher installer](https://danzaimusic.com/firmware/bangbang/install/) identified version 2.0.3 and linked a single FWSC package for THE CREW. The [package](https://danzaimusic.com/firmware/bangbang/install/files/bangbang-fm1-2.0.3-crew.fwsc) passed the FWSC header, file table, firmware and loader CRC checks. It is 609,744 bytes and identifies as `FM-1_900`. Its SHA-256 is `c00de8b82416098954b4c9d705a03a6435011cc45ab5c060fbb059354ae9d82a`.

The browser installer also writes separate vocal data after flashing. Use DanZai's installer for that step. Hardware installation and chip compatibility remain unverified for this package.

## BANG BANG 1.2.1

On 6 December 2026, the installer for version 1.2.1 pointed to two FWSC packages. Both passed the repository's FWSC header, file table, firmware and loader CRC checks. Both are 610,090 bytes and identify as `FM-1_900`.

| Installer option | SHA-256 |
| --- | --- |
| [THE PUPPET](https://danzaimusic.com/firmware/bangbang/install/files/bangbang-fm1-1.2.1.fwsc) | `3980de26b60a25d5f07c835ea9f1e7c37dd1ecd7b68c62a3b3d53bd1f88b6380` |
| [THE CREW](https://danzaimusic.com/firmware/bangbang/install/files/bangbang-fm1-1.2.1-crew.fwsc) | `30d4c35a1292660703ae87acf9712cb47b7e47e0f250bc4dd6443358345cc6bb` |

THE PUPPET was the publisher's default for 1.2.1. The browser installer also writes the robot vocal sample from a separate BBDATA file after flashing. Use DanZai's installer for that step. Hardware installation and chip compatibility remain unverified for both FWSC hashes.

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

## NES, SMS2 and MEGA16 1.0

On 26 December 2026 UTC, the firmware from each linked installer was decoded from its `fw-data` field. All three passed the FWSC header, file table, firmware and loader CRC checks. Their product IDs and SHA-256 digests matched the installer metadata.

| Installer | Product | Bytes | SHA-256 |
| --- | --- | ---: | --- |
| [NES 1.0](https://danzaimusic.com/firmware/nes/NES-1.0-Installer.html) | `FM-1_89010000` | 614,938 | `4912904ea88348860d5e023ed85a17593fe936aad0e39fad33dd14dc58457aaf` |
| [SMS2 1.0](https://danzaimusic.com/firmware/sms2/SMS2-1.0-Installer.html) | `FM-1_88010000` | 614,938 | `4faf1a2459b6e674b2efd14184769e5827442dcf383ea90e0b25fe775b27f763` |
| [MEGA16 1.0](https://danzaimusic.com/firmware/mega16/MEGA16-1.0-Installer.html) | `FM-1_87010000` | 614,938 | `7e4866170b5dfec136ba633edfb8bd2d1570a858341e16c1154f84cdfc1b1dc8` |

The catalog links to the browser installers. Hardware installation and chip compatibility remain unverified for these hashes.

## STREETS 1.0

On 27 December 2026 UTC, the firmware embedded in the [official browser installer](https://danzaimusic.com/firmware/streets/STREETS-1.0-Installer.html) was inspected from its `meta.pkg` field. It passed the FWSC header, file table, firmware and loader CRC checks. The embedded product ID `FM-1_5800` matches the installer metadata. The 931,701-byte package has SHA-256 `1a082d3b4f3c95cbd991d09b6ee3e9b06b44bd12bb02cc3ec6b67e13c67649c8`.

Hardware installation and chip compatibility remain unverified.

## THE LAST DJ SYNTH 1.0

In FM-1 Flasher, refresh **Awesome FM-1**, open **THE LAST DJ SYNTH** and choose **Download**. The app reads the FWSC from DanZai's HTML without running the installer. Version 1.0 needs no separate sound bank. The optional m-bootloader is a separate package in the [browser installer](https://danzaimusic.com/firmware/the-last-dj-synth/THE-LAST-DJ-SYNTH-1.0-Installer.html).

On 29 December 2026 UTC, the package embedded in `meta.pkg` passed the FWSC header, file table, firmware and loader CRC checks. Its product ID `FM-1_47010000` matches the installer metadata. The 616,561-byte package has SHA-256 `a2a22b129f784ff61599350edf5f46dfaf71ff18800f5a4aab6bf40ac0d63d0d`.

The FM-1 Flasher 0.28.3 development build's shared JVM library loaded the local catalog and the downloaded installer, verified the package, reopened it offline and accepted the 602,112-byte flash image for MIDI installation. Simulated MIDI transfers from stock V15 and V16 completed with the expected product ID. The app blocks a direct transition from OPEN V14.

Hardware installation and flash-chip compatibility are unverified. The app requires separate confirmation for unknown compatibility. Check with the firmware author before proceeding. [FM-1 Flasher installation guide](https://github.com/ekim-pl/android-fm1-flasher/blob/main/docs/user-guide.md#forced-installation-when-compatibility-is-unknown)

## December 29 installer checks

On 29 December 2026 UTC, the embedded FWSC packages below passed the repository header, file table and CRC checks. Hardware installation and chip compatibility remain unverified. Use the linked installers for any additional sound data.

| Installer | Version | Product | Bytes | SHA-256 |
| --- | --- | --- | ---: | --- |
| [KIRAKIRA](https://danzaimusic.com/firmware/kirakira/fm1/) | 1.1.0 | `FM-1_46010100` | 915538 | `461e7408ddd930231eb21a8b5a189b09ce749d8e8e5c09dfccfa3b6c4b4ccac2` |
| [MANGLA](https://danzaimusic.com/firmware/mangla/MANGLA-1.0-Installer.html) | 1.0 | `FM-1_62010000` | 614938 | `5dfc179e8ca4104e992f9cc6287575761d14852d7c416e9f124ceb245bf88794` |
| [XMAS](https://danzaimusic.com/firmware/xmas/XMAS-1.0-Installer.html) | 1.0 | `FM-1_52010000` | 997652 | `4bde648a9875e7118abf2c3a3ed11d70050dcc2ca5e59856cf8c4f5cb89ed678` |
| [GHOST IN THE MACHINE](https://danzaimusic.com/firmware/ghost/Ghost-in-the-Machine-1.12-Installer.html) | 1.12 | `FM-1_5800` | 616567 | `86b52fbf80363262a74f25684220d84ce0b785b93ac44d3c218588bdc3aa6f64` |
| [KIRAKIRA (SMK-37 Elite)](https://danzaimusic.com/firmware/kirakira/smk37/) | 1.0.0 | `SMK-37 Elite_946` | 657727 | `9a78d3bb750290f0b39f2b136ae38cec1a78b679ef8ebb0b84ea1dc895d891ed` |
| [BANG BANG (SMK-37 Elite)](https://danzaimusic.com/firmware/bangbang-smk37/install/) | 2.0.3 | `SMK-37 Elite_970` | 657727 | `5008142ae0e279e5dbc3ad020c6a7659c38f5a2193b24fbcab0d5323c8f94210` |

KIRAKIRA uses separate installers and versions for each device. Ghost in the Machine is published as 1.12 with internal metadata `1.12 dev`. BANG BANG for SMK-37 Elite defaults to THE PUPPET. Applying the installer's THE CREW byte changes also passed FWSC checks for the same product and size with SHA-256 `3e2d800b54b26933a45d4231b5ce178533c14ec67fdc02b61307ea0dfed8164a`.
