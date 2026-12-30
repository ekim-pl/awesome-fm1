# FLM Firmware Lab package verification

FLM Firmware Lab (Fabio Lopes Music) publishes both projects under GPL-3.0-only. The publisher marks the listed releases as beta and specifies stock V016 as the starting firmware.

On 2026-12-29, we downloaded the GitHub release assets, checked the FWSC structure and CRCs, matched sizes to GitHub release metadata and matched the calculated SHA-256 values to the publisher's `SHA256SUMS`. Hardware installation was not tested during this review. All listed builds have unknown chip compatibility.

The three recommended packages use `extensions.directDownload` to populate the Flasher catalog's `pkg` field with the model-specific FWSC URL. The GitHub tag and asset ID identify the same file. Android builds with FLM support check the exact SHA-256, model and starting firmware V016. Back up the keyboard before installation. The first boot clears settings in the shared data area. [Publisher's SMK-37 notes](https://github.com/fabiolopesmusic/JPT-8/blob/v1.8/SMK37.md#safety)

## JPT-8

The [JPT-8 patch editor](https://fabiolopesmusic.github.io/JPT-8/patches.html) exchanges 64 USER slots in a `jpt8-user-bank` JSON file. JPT-8 and Jr-106 share the Pro product identifier. A JPT-8 editor protocol reply distinguishes the synth before a bank transfer.

The publisher reports testing on SMK-37 Pro. The SMK-37 Elite and MKE-P37 packages are marked as untested on keyboards. The MKE-P37 build is available through the publisher's installer and release page. The catalog currently accepts SMK-37 Pro and Elite packages for this project. [Project and installer](https://fabiolopesmusic.github.io/JPT-8/) · [v1.8 release](https://github.com/fabiolopesmusic/JPT-8/releases/tag/v1.8)

## Jr-106

The publisher reports testing on SMK-37 Pro. Both published firmware assets target that model. The reviewed v0.7 recommendation supersedes the v0.5 Mutant Cloud entry in the main catalog. [v0.7 release](https://github.com/fabiolopesmusic/Jr-106/releases/tag/v0.7) · [v0.5 release](https://github.com/fabiolopesmusic/Jr-106/releases/tag/v0.5)

## Inspected packages

| Asset | Product | Bytes | SHA-256 |
| --- | --- | ---: | --- |
| [jpt8-smk37-pro-v1.8.fwsc](https://github.com/fabiolopesmusic/JPT-8/releases/download/v1.8/jpt8-smk37-pro-v1.8.fwsc) | `SMK-37 Pro_900` | 651202 | `fca14f0447e36d760eb9473554956111521e66be2f5dcd8591ac38f4c9561ec2` |
| [jpt8-smk37-elite-v1.8.fwsc](https://github.com/fabiolopesmusic/JPT-8/releases/download/v1.8/jpt8-smk37-elite-v1.8.fwsc) | `SMK-37 Elite_900` | 651206 | `b5daac6ef35f11aa0174f1949ec4cae60bf6e8eb54292fe12612884f7f5114e3` |
| [jr106-smk37-pro-v0.7.fwsc](https://github.com/fabiolopesmusic/Jr-106/releases/download/v0.7/jr106-smk37-pro-v0.7.fwsc) | `SMK-37 Pro_900` | 651202 | `0da72158a4d96337978dcfaaa58f0f3de26472a939c04404862833c5bb400026` |
| [jr106-smk37-pro-v0.5.fwsc](https://github.com/fabiolopesmusic/Jr-106/releases/download/v0.5/jr106-smk37-pro-v0.5.fwsc) | `SMK-37 Pro_900` | 651202 | `d954c7a385cd0d5c4ba289f9e2c4469eec2c33a583c7a7a1e734811bc5bda869` |
