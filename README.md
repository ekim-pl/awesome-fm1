# Awesome FM-1

![Awesome FM-1 logo and icon](assets/branding/branding-board.png)

[![Catalog CI](https://github.com/ekim-pl/awesome-fm1/actions/workflows/catalog-ci.yml/badge.svg)](https://github.com/ekim-pl/awesome-fm1/actions/workflows/catalog-ci.yml)
[![Website build](https://github.com/ekim-pl/awesome-fm1/actions/workflows/pages.yml/badge.svg)](https://github.com/ekim-pl/awesome-fm1/actions/workflows/pages.yml)
[![Project website](https://img.shields.io/badge/website-awesome--fm1-blue)](https://ekim-pl.github.io/awesome-fm1/)

A community-maintained directory of firmware for the **M-VAVE FM-1**, **SMK-37 Pro** and **SMK-37 Elite**. Discover projects, find their original publishers, and help keep firmware sources accurate and accessible.

A companion project to [FM-1 Flasher](https://github.com/ekim-pl/android-fm1-flasher), the experimental Android firmware browser and USB MIDI flasher. The app supports built-in and custom firmware catalogs. Visit the [FM-1 Flasher website](https://ekim-pl.github.io/android-fm1-flasher/) for app documentation.

Awesome FM-1 brings together publisher download links, project repositories, release information, and documented compatibility evidence in a consistent catalog. We welcome contributions from firmware authors, musicians, developers, and anyone who discovers a useful FM-1 project.

Awesome FM-1 is independent and is not affiliated with the creators of the listed projects. We encourage you to visit their project pages and support their work.

**Know a firmware project we should include? Open a pull request with its package URL or project repository URL.** A link and a short description are enough to start a review; a complete catalog entry is welcome too.

The Git tree stores catalog metadata. Publishers host the packages, including the JPT-8 Live builds in this project’s GitHub Releases. Inclusion identifies a source; it does not certify a firmware package or establish hardware compatibility.

## Explore

- [Firmware directory](#firmware-directory) · [Use the catalogs](#use-the-catalogs)
- [Contributing](#contributing) · [Format and maintenance](#format-and-maintenance)
- [Project website](#project-website) · [Licenses and attribution](#attribution)

## Firmware directory

| Device | Firmware | Publisher | Links and verification |
| --- | --- | --- | --- |
| FM-1 | [SHRUB](https://shrub.audio/), wavetable synthesizer with a browser editor | Xfer Inc. | [Verification history](docs/verification.md) |
| FM-1 | [SLOOP](https://github.com/isod89/sloop-fm1), groovebox | isod89 | [Verification history](docs/sloop-verification.md) |
| FM-1 | [KARMA](https://eatyourgreensstudio-dotcom.github.io/karma-fm1/), four-track groovebox with a 64-step sequencer, sampling and USB audio | Ariel Muchnik | [Catalog](catalogs/mutant-karma.json) · [Editor](https://eatyourgreensstudio-dotcom.github.io/karma-fm1/webapp/editor/) · [Verification](docs/karma-verification.md) |
| FM-1 | [KMEN](https://kmen.app/), eight-track groovebox for live tekno | spiralshawty | [Browser installer](https://kmen.app/install/) · [Simulator](https://kmen.app/sim/) · [Verification](docs/kmen-verification.md) |
| FM-1 | [PERF-1](https://github.com/deamonSLINKY/PERF-1), generative groovebox for live performance | deamonSLINKY | [Catalog](catalogs/perf-1.json) · [GitHub Releases](https://github.com/deamonSLINKY/PERF-1/releases) · [Browser installer](https://deamonslinky.github.io/PERF-1/install/) |
| FM-1 | [SOL-1](https://ekim-pl.github.io/solfeggio-fm1/), standalone instrument for layered tones, weather soundscapes, and percussion | ekiM | [Stable release 0.3.6](https://github.com/ekim-pl/solfeggio-fm1/releases/tag/v0.3.6) · [Verification](docs/sol-1-verification.md#036) |
| FM-1 | [Teachie Beachie](https://github.com/davydegravy/teachie-beachie-fm1), thirty interactive lessons on the FM-1, built on SLOOP 3 | davydegravy | [Browser installer](https://davydegravy.github.io/teachie-beachie-fm1/) |
| FM-1 / SMK-37 Pro / Elite | [fm1-dock](https://joakimeriksson.github.io/fm1-dock/), modular firmware for instruments, MIDI tools, and effects | Joakim Eriksson | [Modules and verification](docs/fm1-dock-1.2.0-verification.md) |
| FM-1 / SMK-37 Pro / Elite | [BARK-EP](https://github.com/areichow/bark-ep), physically modelled electric pianos | Aaron Reichow | [GitHub Releases](https://github.com/areichow/bark-ep/releases) |
| FM-1 | [HYP-1](https://rustypawz.github.io/fm1-HYP1/), generative techno and acid groovebox | RedtailWorks | [Browser installer](https://rustypawz.github.io/fm1-HYP1/install/) |
| FM-1 | [XCHORD](https://xrcstrecords.github.io/fm1-xchord/), chord and scale MIDI controller | XRCST | [GitHub Releases](https://github.com/xrcstrecords/fm1-xchord/releases) |
| FM-1 / SMK-37 Pro / Elite | [OberVave](https://github.com/zvenson/obervave), analog-style polyphonic synthesizer | zvenson | [GitHub Releases](https://github.com/zvenson/obervave/releases/tag/v4.0) |
| FM-1 | [ACID-1](https://seppolanden-debug.github.io/303/), 303-style bass synthesizer and 16-step sequencer | seppolanden-debug (Kuoppa) | [GitHub Releases (beta)](https://github.com/seppolanden-debug/303/releases/tag/v0.1) |
| FM-1 | [ATEK303](https://animatek.github.io/FM1-Animatek/), acid bass synthesizer and pattern generator | Animatek | [GitHub Releases](https://github.com/animatek/FM1-Animatek/releases/tag/atek303-v1.6.1) |
| FM-1 | [Fune](https://github.com/hugelton/Fune), multitrack music studio (beta on FM-1) | Hügelton Instruments | [Verification](docs/fune-sloop-multichannel-verification.md) |
| FM-1 | [Flurry](https://substatica.github.io/flurry-fm1/), generative music box with snowfall-triggered notes | substatica | [Browser installer](https://substatica.github.io/flurry-fm1/install/) · [Verification](docs/flurry-verification.md) |
| FM-1 | [PEAK](https://infoarchivio01-cpu.github.io/peak-fm1/), eight-voice synthesizer with a step sequencer (beta) | ArchivOne | [Catalog](catalogs/peak-fm1.json) · [Guide](https://infoarchivio01-cpu.github.io/peak-fm1/guide/) · [Verification](docs/peak-fm1-verification.md) |
| FM-1 | [DCO-2](https://github.com/fredconte-code/dco-2), six-voice synthesizer inspired by the Roland Alpha Juno-2 | Conte Audio Lab | [GitHub Releases](https://github.com/fredconte-code/dco-2/releases) · [Browser editor](https://fredconte-code.github.io/dco-2/) |
| FM-1 / SMK-37 Pro / Elite | [S1Vave](https://andrewgg.one/s1vave/), dual-oscillator synthesizer inspired by the Roland SH-101 and S-1 | Andrew GG | [Release 3.0](https://github.com/AndrewGG88/S1Vave/releases/tag/v3.0) |
| FM-1 | [Matrix 6000](https://github.com/fredconte-code/matrix-6000), six-voice synthesizer inspired by the Oberheim Matrix-1000, Matrix-6 and Matrix-6R | Conte Audio Lab | [GitHub Releases](https://github.com/fredconte-code/matrix-6000/releases) · [Browser editor](https://fredconte-code.github.io/matrix-6000/) |
| FM-1 | [fm1-d50 (xrcstrecords)](https://github.com/xrcstrecords/fm1-d50), Roland D-50 emulation requiring a user-supplied D-50 data file | xrcstrecords | [Browser installer](https://xrcstrecords.github.io/fm1-d50/install/) · [Verification](docs/fm1-d50-xrcstrecords-verification.md) |
| FM-1 | [Solinaesque](https://github.com/rev3rend/solinaesque) | R. Luke DuBois | [Browser installer](https://rev3rend.github.io/solinaesque/webapp/installer/) |
| FM-1 | [Looching 2026](https://github.com/rev3rend/looching2026) | R. Luke DuBois and Brad Garton | [Browser installer](https://rev3rend.github.io/looching2026/webapp/installer/) |
| FM-1 | [Percolator](https://github.com/rev3rend/percolator) | R. Luke DuBois | [Browser installer](https://rev3rend.github.io/percolator/webapp/installer/) |
| FM-1 | [Blue Vocoder](https://github.com/rev3rend/bluevocoder) | R. Luke DuBois | [Browser installer](https://rev3rend.github.io/bluevocoder/webapp/installer/) |
| FM-1 | [Wavegrains](https://github.com/rev3rend/wavegrains) | R. Luke DuBois | [Browser installer](https://rev3rend.github.io/wavegrains/webapp/installer/) |
| FM-1 | [Thirteen](https://github.com/hansteg/thirteenedo) | Hans Tammen | [Browser installer](https://hansteg.github.io/thirteenedo/webapp/installer/) |
| FM-1 | [CLATTER Pocket](https://github.com/clickysteve/clatter-pocket), generative drum machine and sequencer | allmyfriendsaresynths | [GitHub Releases](https://github.com/clickysteve/clatter-pocket/releases) |
| FM-1 | [ChoralRoot](https://github.com/Quixotic7/ChoralRootFM1), chord instrument | Quixotic7 | [Verification history](docs/choralroot-verification.md) |
| FM-1 | [Rhythmer](https://jazzyrhythmer.github.io/rhythmer/), groovebox | Jazzy Rhythmer | [GitHub Releases](https://github.com/jazzyrhythmer/rhythmer/releases) · [Verification](docs/jazzy-rhythmer-verification.md) |
| FM-1 | [JAZZY](https://jazzyrhythmer.github.io/jazzy/), multi-engine synthesizer and drum firmware | Jazzy Rhythmer | [GitHub Releases](https://github.com/jazzyrhythmer/jazzy/releases) · [Verification](docs/jazzy-rhythmer-verification.md) |
| FM-1 | [FMPC3000](https://jazzyrhythmer.github.io/fmpc3000/), lo-fi sampler and sequencer | Jazzy Rhythmer | [Verification](docs/fmpc3000-verification.md) |
| FM-1 | [OG Synth](https://ogsynth.cc/), multi-engine synthesizer | Mike Johnson Beats | [Verification](docs/og-synth-verification.md) |
| FM-1 | [ARBI MPE](https://github.com/theprinterlightstudio-lab/MPE-Firmware), MIDI Polyphonic Expression firmware | The Printer Light Studio | [Raw firmware](https://raw.githubusercontent.com/theprinterlightstudio-lab/MPE-Firmware/bdc244a3dc88373aaa042735e342594bad7e84a8/site/firmware/ARBI-MPE-1-V1.0.fwsc) |
| FM-1 | [EXS/MT4](https://exsiderurgica.github.io/turing-groovebox-site/mt4/), four-voice generative groovebox | Exsiderurgica | [Verification](docs/exs-mt4-verification.md) |
| FM-1 | [BANG BANG](https://danzaimusic.com/firmware/bangbang/), generative groovebox | DanZai | [Verification](docs/danzai-verification.md) |
| FM-1 | [SAMPLA](https://danzaimusic.com/firmware/sampla/), USB audio sampler | DanZai | [Browser installer and studio](https://danzaimusic.com/firmware/sampla/SAMPLA-1.6.1-Installer.html) · [Manual](https://danzaimusic.com/firmware/sampla/readme/) |
| FM-1 | [Camel Groove](https://github.com/JiannisCamel/camel-groove), generative techno and rebetiko groovebox (beta) | JiannisCamel | [Browser emulator](https://camel-groove.netlify.app/emu/) · [Catalog](catalogs/camel-groove.json) |
| FM-1 | [SUPER16](https://danzaimusic.com/firmware/super16/), 16-bit console-inspired groovebox | DanZai | [Browser installer](https://danzaimusic.com/firmware/super16/SUPER16-1.0.2-Installer.html) |
| FM-1 | [NES](https://danzaimusic.com/firmware/nes/), NES-style chiptune groovebox | DanZai | [Browser installer](https://danzaimusic.com/firmware/nes/NES-1.0-Installer.html) |
| FM-1 | [SMS2](https://danzaimusic.com/firmware/sms2/), Master System II-style chiptune groovebox | DanZai | [Browser installer](https://danzaimusic.com/firmware/sms2/SMS2-1.0-Installer.html) |
| FM-1 | [MEGA16](https://danzaimusic.com/firmware/mega16/), Mega Drive and Genesis-style groovebox | DanZai | [Browser installer](https://danzaimusic.com/firmware/mega16/MEGA16-1.0-Installer.html) |
| FM-1 | [STREETS](https://danzaimusic.com/firmware/streets/), hip-hop groovebox with an MPC-style looper | DanZai | [Browser installer](https://danzaimusic.com/firmware/streets/STREETS-1.0-Installer.html) |
| FM-1 | [KIRAKIRA](https://danzaimusic.com/firmware/kirakira/) | DanZai | [Browser installer](https://danzaimusic.com/firmware/kirakira/fm1/) · [Verification](docs/danzai-verification.md#december-29-installer-checks) |
| FM-1 | [MANGLA](https://danzaimusic.com/firmware/mangla/) | DanZai | [Browser installer](https://danzaimusic.com/firmware/mangla/MANGLA-1.0-Installer.html) · [Verification](docs/danzai-verification.md#december-29-installer-checks) |
| FM-1 | [XMAS](https://danzaimusic.com/firmware/xmas/) | DanZai | [Browser installer](https://danzaimusic.com/firmware/xmas/XMAS-1.0-Installer.html) · [Verification](docs/danzai-verification.md#december-29-installer-checks) |
| FM-1 | [GHOST IN THE MACHINE](https://danzaimusic.com/firmware/ghost/) | DanZai | [Browser installer](https://danzaimusic.com/firmware/ghost/Ghost-in-the-Machine-1.12-Installer.html) · [Verification](docs/danzai-verification.md#december-29-installer-checks) |
| SMK-37 Elite | [KIRAKIRA (SMK-37 Elite)](https://danzaimusic.com/firmware/kirakira/) | DanZai | [Browser installer](https://danzaimusic.com/firmware/kirakira/smk37/) · [Verification](docs/danzai-verification.md#december-29-installer-checks) |
| SMK-37 Elite | [BANG BANG (SMK-37 Elite)](https://danzaimusic.com/firmware/bangbang-smk37/) | DanZai | [Browser installer](https://danzaimusic.com/firmware/bangbang-smk37/install/) · [Verification](docs/danzai-verification.md#december-29-installer-checks) |
| FM-1 | [THE LAST DJ SYNTH](https://danzaimusic.com/firmware/the-last-dj-synth/), 12-track techno groovebox | DanZai | [FM-1 Flasher](docs/danzai-verification.md#the-last-dj-synth-10) · [Browser installer](https://danzaimusic.com/firmware/the-last-dj-synth/THE-LAST-DJ-SYNTH-1.0-Installer.html) |
| FM-1 | [STEPPA](https://danzaimusic.com/firmware/steppa/), bass-music groovebox | DanZai | [Browser installer](https://danzaimusic.com/firmware/steppa/install/) |
| FM-1 | [INTREPID](https://danzaimusic.com/firmware/intrepid/), weather-driven generative instrument | DanZai | [Browser installer](https://danzaimusic.com/firmware/intrepid/INTREPID-1.0.1-Installer.html) |
| FM-1 | [FM-AI](https://danzaimusic.com/firmware/fm-ai/), groovebox with an on-device neural network | DanZai | [Browser installer](https://danzaimusic.com/firmware/fm-ai/install/) · [Verification](docs/danzai-verification.md#fm-ai-10) |
| FM-1 | [Switch Blade](https://github.com/OllieNicklinUK/switchblade), four-track synthesizer with a drum machine | Ollie Nicklin | [Verification](docs/switchblade-verification.md) |
| FM-1 | [MediAdTor](https://github.com/AdTurntables/MediAdTor), low-latency Bluetooth audio bridge (beta) | AdTurntables | [Verification](docs/mediadtor-verification.md) |
| FM-1 | [SUM-1](https://sum-1.io/), four-channel USB audio mixer and USB-MIDI controller (beta) | grownseed | [GitHub Releases](https://github.com/grownseed/sum-1/releases) · [Browser installer](https://sum-1.io/#flash) |
| FM-1 | [VizardFM](https://github.com/grownseed/vizardfm), audio-reactive visual synthesizer and live VJ controller | grownseed | [GitHub Releases](https://github.com/grownseed/vizardfm/releases) · [Browser installer](https://vizardfm.com/) |
| FM-1 | [GRANULAR-1](https://github.com/psharp5/granular-1), polyphonic granular synthesizer | P# | [Verification](docs/mutant-cloud-firmware-verification-2026-12-19.md) |
| FM-1 | [LOOM-8](https://github.com/charlesvestal/fm1-loom), groovebox with MIDI clock sync | Charles Vestal |  |
| FM-1 / SMK-37 Pro / Elite | [Remanence](https://github.com/jaak-stjaaques/Remanence), looper with progressive tape degradation | jaak-stjaaques |  |
| FM-1 / SMK-37 Pro / Elite | [setBfree B3 Organ](https://github.com/R-Jeb/setBfree-fm1), drawbar organ | R-Jeb | [Browser installer](https://r-jeb.github.io/setBfree-fm1/) |
| SMK-37 Pro / Elite | [LIVEnPERF Yei Edition](https://github.com/jimmhyaraya/livenperf-yei), five synthesizers in one firmware (beta) | jimmhyaraya | [Browser installer](https://livenperf.jimmhy.band/yei/install/) |
| SMK-37 Pro | [Snoop37](https://github.com/genkigenki/sloop-fm1), unofficial SLOOP port | genkigenki | [Verification](docs/migration-rollout.md) |
| SMK-37 Elite | [Snoop37](https://github.com/genkigenki/sloop-fm1), unofficial SLOOP port | genkigenki | [Verification](docs/migration-rollout.md) |
| SMK-37 Pro / Elite | [SLOOP Multichannel](https://github.com/MiloMeowzers/mewcoder-smk37/releases/tag/v2.8.1-smk37.1), groovebox with six USB audio stems | MiloMeowzers | [Verification](docs/fune-sloop-multichannel-verification.md) |
| SMK-37 Pro / Elite | [LOOP.Y Flow](https://tzrmes-max.github.io/TzR-Flows/), MIDI controller firmware for Loopy Pro with clip feedback | TzR Flows | [Browser installer](https://tzrmes-max.github.io/TzR-Flows/install/) · [Simulator](https://tzrmes-max.github.io/TzR-Flows/try/) · [Verification](docs/loopy-flow-verification.md) |
| SMK-37 Pro / Elite | [Fune](https://github.com/hugelton/Fune), multitrack music studio (alpha on SMK-37) | Hügelton Instruments | [Verification](docs/fune-sloop-multichannel-verification.md) |
| SMK-37 Pro / Elite | [JPT-8](https://fabiolopesmusic.github.io/JPT-8/), Jupiter-8-inspired eight-voice synthesizer (beta) | FLM Firmware Lab | [GitHub Releases](https://github.com/fabiolopesmusic/JPT-8/releases) · [Verification](docs/flm-firmware-lab-verification.md#jpt-8) |
| SMK-37 Pro / Elite | [JPT-8 Live](https://github.com/ekim-pl/awesome-fm1/releases/tag/jpt8-live-v1.8-L1), unofficial build for live patch editing in FM-1 Flasher (experimental) | ekim-pl, based on JPT-8 by FLM Firmware Lab | [Pro](catalogs/jpt-8-live-smk37-pro.json) · [Elite](catalogs/jpt-8-live-smk37-elite.json) · [Verification](docs/jpt8-live-verification.md) |
| SMK-37 Pro | [Jr-106](https://github.com/fabiolopesmusic/Jr-106), Juno-106-inspired six-voice synthesizer (beta) | FLM Firmware Lab | [GitHub Releases](https://github.com/fabiolopesmusic/Jr-106/releases) · [Verification](docs/flm-firmware-lab-verification.md#jr-106) |

See the [published catalog](https://ekim-pl.github.io/awesome-fm1/catalog.json) for recommended versions. The [migration report](docs/migration-rollout.md) records package structure, CRC, size, hash and product checks for the five original entries. Hardware installation remains untested.

### fm1-dock modules

Install KR-1, ROBOTIQUE 3, FREEVERB, KLINGKLANG 0.3.3 and VARIA 0.3.1 from the [fm1-dock module catalog](https://joakimeriksson.github.io/fm1-dock/#modules). Santein also offers [ROBOTIQUE 4](https://github.com/Santein/fm1-robotique/releases/tag/v4) as a standalone module download. The [fm1-dock 1.2.0 notes](docs/fm1-dock-1.2.0-verification.md) list all six new modules and twelve updates.

### Publisher downloads

- **HellRaiser** by Potato Studios is a virtual vacuum-tube synthesizer for the M-VAVE FM-1. The publisher offers version 1.0.8 beta for installation through download mode. [Release notes and download](https://github.com/PotatoStudios/HellRaiser/releases/tag/v1.0.8-beta)

## Use the catalogs

- **M-VAVE OPEN:** The [refresh workflow](.github/workflows/third-party.yml) updates the [M-VAVE OPEN feed](https://ekim-pl.github.io/awesome-fm1/official/mvave-open.json) for FM-1 OPEN and SMK-37 Pro and Elite (OPEN and Factory) from the official workbenches. Firmware packages are hosted by M-VAVE.
- **SMK-37 Factory V16:** The [standalone V16 feed](official/smk37-stock.json) contains the factory packages for SMK-37 Pro and Elite.
- **The Firmware Hub:** The [refresh workflow](.github/workflows/third-party.yml) publishes an unchanged [snapshot of the source catalog](https://ekim-pl.github.io/awesome-fm1/tfh/catalog.json). Resolve relative URLs against the original host. Firmware list by [The Firmware Hub](https://thefirmwarehub.com/) under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The makers retain rights to their descriptions and artwork.

- **Mutant Cloud:** Every eight hours the workflow publishes the [Awesome FM-1 Mutant Cloud package index](https://ekim-pl.github.io/awesome-fm1/mutant/catalog.json) with metadata credited to Mutant Cloud and the firmware authors. The index links to the original packages. Clients can also use the [upstream catalog](https://mutant.cloud/catalog.json). The [upstream license notice](https://github.com/konsumer/mutantcloud#license) covers code and identifies ownership of maker listings. See the [integration notes](docs/superpowers/specs/2026-12-13-mutant-cloud-and-source-priority.md).
- **Combined catalog:** subscribe to one feed for FM-1, SMK-37 Pro and SMK-37 Elite via [GitHub Pages](https://ekim-pl.github.io/awesome-fm1/catalog.json) or [raw GitHub](https://raw.githubusercontent.com/ekim-pl/awesome-fm1/main/catalog.json).
- **Versioned repository:** the [unsigned index](https://ekim-pl.github.io/awesome-fm1/repo/v1/index.json) contains all project records and their release histories. Signed snapshots require [publisher configuration](docs/firmware-repository.md#publish-a-signed-repository).

Android FM-1 Flasher enables Awesome FM-1, Awesome M-VAVE, Awesome The Firmware Hub and Awesome FM-1 Mutant Cloud by default. Direct Mutant Cloud is optional. The app also supports custom JSON subscriptions. Unknown hardware compatibility remains subject to the app’s installation policy. See the [app documentation](https://github.com/ekim-pl/android-fm1-flasher) for source settings available in your version.

## Third-party discovery catalog

[third-party/catalog.json](third-party/catalog.json) is an automatically refreshed discovery list, separate from the reviewed firmware directory above. Candidate projects come from [2bbb's firmware collection](https://github.com/2bbb/fm1-firmware-collection) and the firmware section of [aroum's directory](https://github.com/aroum/fm1-custom-fw).

The main [catalog.json](catalog.json) combines reviewed projects with automatically inspected packages from Mutant Cloud, The Firmware Hub and the discovery feed. Subscribe to this single URL for all three sources. The refresh checks the FWSC structure, CRC, product, size and SHA-256. Entries with an `origin` field are automatic imports. For FM-1 packages, `chipSources` records flash chip reports from Mutant Cloud and The Firmware Hub matched by SHA-256, product and size. These reports can change the Flasher’s installation decision. They do not establish hardware testing. See [import rules](docs/firmware-repository.md#automatic-package-imports). The versioned signed index and individual project feeds retain their reviewed recommendations.

The following limitations apply to the raw discovery list.

Entries are unreviewed and may describe other devices, tools, unavailable projects or works in progress. Entries whose GitHub repository returned HTTP 404 or 410 carry `"active": false`. Filtered duplicates retain this flag in `aggregation.cleanup.removed`. Missing metadata remains null. It does **not** satisfy the installation catalog schema; do not use it by itself to authorize downloads or flashing.

### Access the third-party feed

The raw discovery list is available at <https://raw.githubusercontent.com/ekim-pl/awesome-fm1/main/third-party/catalog.json>. FM-1 Flasher cannot import it as a custom JSON catalog: its parser requires a valid `sha256` and `product` for every entry, and the discovery list includes entries without them. To explore a project in the app, add its GitHub repository or a direct package URL as a separate source when supported; see the [FM-1 Flasher source documentation](https://github.com/ekim-pl/android-fm1-flasher#catalog-providers-and-authentication).

The [refresh workflow](.github/workflows/third-party.yml) runs at 03:17, 11:17 and 19:17 UTC. Each run requests a fresh Mutant Cloud catalog, reuses other source responses for 24 hours, rebuilds the discovery feed and [upstream inventory](third-party/inventory.jsonl), and commits changes to `main`. To start it manually, select **Actions → Refresh third-party catalog → Run workflow → main**. Locally, run the inventory before filtering the discovery feed.

```sh
python3 scripts/inventory.py
python3 scripts/aggregate_third_party.py --output third-party/catalog.json --exclude-hub --unique-code --unique-names
```

Keep the cache under `.cache/fm1-catalog` between runs to limit Hub catalog requests to once per 24 hours under the Hub's terms. `--offline` uses cached inputs. The workflow preserves the cache between runs. The file is also published at `https://ekim-pl.github.io/awesome-fm1/third-party/catalog.json` with Pages.

## Project website

The [project website](https://ekim-pl.github.io/awesome-fm1/) is published in English. The GTranslate globe in the header offers automatic translation. Older language links open the English page and request the corresponding translation.

Build locally with `python3 scripts/build_site.py`. Output goes to `_site/`. Edit [English content](website/content.json), [styles](website/style.css) and [shared Pages translation component](scripts/pages_template/theme/assets/translate.js). The website lists recommended releases from the generated standalone catalogs and links to the original publishers, JSON feeds, and contribution guidelines. The [Pages workflow](.github/workflows/pages.yml) checks PR builds and deploys from `main` after pushes, successful discovery refreshes, manual runs and on a weekly schedule. GitHub Pages must use **GitHub Actions** as its source.

## Contributing

Open a **Suggest a firmware project** issue with the publisher link, or submit a pull request. Maintainers can help with the catalog details.

Contribute original code under MIT and original reviewed catalog metadata under CC BY 4.0. Identify third-party material, preserve its notices and include the source URL. See the [license scope](LICENSE.md).

### Submit a firmware source

1. Fork this repository and create a branch for your contribution.
2. Choose either submission path below.
3. Open a pull request describing the project and linking to its original publisher. Keep each PR focused on one project or a closely related update.
4. Respond to review questions and make any requested corrections. Maintainers review provenance, metadata, and available evidence before adding a source to the published catalog.

**URL-only submission:** add a short Markdown file under `submissions/`, for example `submissions/my-firmware.md`, using the template below. The directory can be created with your first submission. These files are review proposals and are not imported by the catalog builder. Maintainers can help turn an accepted proposal into a catalog entry; missing package details must be resolved before publication.

```markdown
# Firmware source proposal

- Project name:
- Short description:
- Author / publisher:
- Project website:
- Package URL and/or repository URL:
- Release / version (if known):
- FM-1 compatibility evidence (or "unknown"):
- Your relationship to the project (author, user, or other):
- Additional notes (beta status, license, installation docs, etc.):
```

Provide at least one publicly accessible HTTPS package or repository URL. A repository URL is sufficient for proposing a project, even if it does not yet publish a downloadable package. Clearly label projects without installable releases. Do not commit firmware binaries.

**Complete catalog submission:** add or update a reviewed record in `projects/`, using [projects/shrub.json](projects/shrub.json) and the [repository schema](schema/repository.schema.json) as references. Include verification notes in `docs/` when introducing a package or changing its hash or compatibility claims. Regenerate the legacy exports and run the checks below before opening your PR.

### Catalog entry requirements

Keep the project ID stable and record its publisher, description and links. For an installable release, include the exact publisher asset URL, SHA-256, byte size, observed product ID for the target device, release channel and verification evidence. For GitHub assets include the owner/repository, release tag and numeric asset ID. Use `legacyChip: "unknown"` until there is hardware evidence for the exact package.

A hash records which bytes were reviewed. Distinguish package inspection from hardware installation evidence. See the [repository guide](docs/firmware-repository.md#contribute-a-project-or-release) for recommended releases, availability and withdrawals.

### Project guidelines

- **Link to the original source.** Prefer the author's website, repository, and release assets. Explain any alternate host and its relationship to the publisher.
- **Respect authors and distribution rights.** Preserve attribution and relevant license information. A public download link does not grant permission to redistribute the package.
- **Make claims reviewable.** Link supporting release notes or documentation. Mark uncertain details as unknown and disclose beta status and known limitations.
- **Keep updates traceable.** Explain changed URLs, versions, hashes, and compatibility claims. Never replace an expected hash simply to make a failed download pass.
- **Avoid duplicates and promotional copy.** Check existing entries first. Describe what a project does in neutral, useful language.
- **Collaborate respectfully.** Discuss evidence and technical details constructively. Harassment, impersonation, and knowingly misleading submissions are not acceptable.
- **Report stale or incorrect entries.** Open an issue or a focused correction PR with the affected entry, source URL, and evidence. Maintainers may defer or remove entries whose provenance or accuracy cannot be established.

## Format and maintenance

Edit the reviewed records under `projects/`. GitHub Actions checks the records, prepares candidate publisher updates and publishes the [versioned repository](docs/firmware-repository.md). The separate [FM-1 Flasher integration plan](docs/android-fm1-flasher-repository-plan.md) covers signed subscriptions and migration of existing app data.

To rebuild just the root `catalog.json` from `catalogs/` and `imports/verified.json`, run `python3 scripts/catalog.py` with the development dependencies installed. On `main`, the **Rebuild main firmware catalog** workflow runs after component or generator changes and can also be started manually in GitHub Actions. It verifies the result against the reviewed project records before committing a changed `catalog.json`.

Run these commands before submitting a change.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-dev.txt
.venv/bin/python scripts/repository.py
.venv/bin/python scripts/repository.py --check
.venv/bin/python -m unittest discover -s tests -v
.venv/bin/python scripts/build_site.py
.venv/bin/python scripts/repository.py --check --index _site/repo/v1/index.json
```

The [legacy catalog schema](schema/catalog.schema.json) still applies to the generated `catalog.json` and `catalogs/*.json` exports used by current flasher builds. The Hub's package rules remain specific to that source. [Hub catalog terms](https://thefirmwarehub.com/kb/#catalog)

## Daily repository popularity

The production URL for FM-1 Flasher is [popularity.json on main](https://raw.githubusercontent.com/ekim-pl/awesome-fm1/main/popularity.json). It becomes available after the first approved publication. [Daily GitHub popularity](.github/workflows/popularity.yml) runs after each successful **Refresh third-party catalog** on `main`, including manual refreshes without catalog changes. It reads the local root, TFH, Mutant and third-party snapshots. The 05:17 UTC fallback skips collection if the index was updated since 03:17 UTC that day. To refresh just the ranking on demand, select **Actions → Daily GitHub popularity → Run workflow → main** and clear **dry_run** to publish. Leave it selected to preview the results. Only explicit GitHub `firmwares[].repo` values contribute. Packages sharing a GitHub node share one score. Lowercase aliases point directly to the current repository name. This signal describes repository popularity only. It gives no assurance of package safety or compatibility and stays outside the signed firmware manifest.

[Schema v1](schema/popularity.schema.json) limits the public UTF-8 document to 2 MiB. Clients can ignore extra fields and sort on the published score. An absent repository has no rank. Algorithm v1 weights stars, downloads and forks by 45, 40 and 15. Each metric gives zeros zero points and ranks positive values from 1, averaging ties and multiplying by 100 divided by the positive count. The weighted mean rounds once to one decimal place, half up. Change `algorithmVersion` for a new formula and `schemaVersion` for incompatible format changes.

Downloads sum distinct GitHub release asset IDs ending in `.fwsc` case-insensitively across public releases, including prereleases and excluding drafts. Deleted files disappear from the count. Reuploads have new IDs. Zero means matching assets exist with no downloads. With no matching assets, downloads are `null` and the remaining weights divide by 60. This can put a repository ahead of one with a measured zero.

`updated` records generation time in UTC. On transient failures the last complete observation keeps its original `observedAt` for at most seven days and receives a new score in the current population. Private, missing and removed projects drop out. At least 90% of unique input names must return complete fresh measurements before merging aliases. Validate this initial threshold on Unstable. Exhausted budget with unfinished work, invalid input catalogs, an empty population or failed validation prevent publication. The last published file stays available. Only fresh counts, node IDs and observation times enter the 31-day UTC history under `history/popularity/`. A repeat run replaces that day's snapshot. Pages excludes history. There is no trend ranking in v1.

### Pilot and first publication

1. Use Python 3.12 with `requirements-dev.txt`. Run **Daily GitHub popularity** on `main` with **dry_run** selected, or supply a read-only `GITHUB_TOKEN` through the collection process environment and run `python -m scripts.refresh_popularity --dry-run`. Both automatic triggers remain trials until the first manual publication. Offline tests use synthetic responses and never establish production coverage.
2. Review the Actions summary or local `.cache/popularity/report.json` alongside `.cache/popularity/popularity.json`. Record per-source coverage and skipped rows, GraphQL points, elapsed seconds, bytes, stale and missing counts, shared repositories and the top 30 in the change description. Review null and zero shares separately. Compare stars, forks and release downloads manually for five projects, including a multi-release project and one with no matching asset. Explain discrepancies before approval. If the run exceeds the budget, keep publication disabled and split collection across reset windows using intermediate Actions artifacts. Merge all observations before scoring and validating a single candidate.
3. After review, repeat the full collection without the flag using `python -m scripts.refresh_popularity` locally or dispatch on `main` with **dry_run** cleared for the first bot publication. Only the read job fetches statistics. The write job reconstructs the candidate against the same SHA and pushes only the index and dated history. A changed base triggers one new collection. If it changes again, dispatch a fresh run. Never force push.
4. Verify two consecutive successful updates with increasing timestamps and run the checks below on the published commit. Fetch the Raw URL and compare its bytes to that commit before enabling Flasher sorting. Allow for cache propagation. A [bot push may skip push workflows](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/trigger-a-workflow). After the next normal Pages build compare [the Pages copy](https://ekim-pl.github.io/awesome-fm1/popularity.json) with `git show "$PAGES_SHA:popularity.json"` for that build. Keep the existing firmware signing schedule.

```sh
python -m scripts.refresh_popularity --check
python -m unittest discover -s tests -v
python scripts/catalog.py --check
python scripts/repository.py --check
python scripts/build_site.py
cmp popularity.json _site/popularity.json
curl -fsS https://raw.githubusercontent.com/ekim-pl/awesome-fm1/main/popularity.json | cmp popularity.json -
```

Before first publication the site builds without the index. The strict offline check and byte comparisons require a file. Catalog CI checks Git history to detect deletion after publication.

### Recovery

Disable **Daily GitHub popularity** and stop pending writes. Restore verified counters and aliases from a known good commit, keeping each original `observedAt`. Remove expired and withdrawn entries and dangling aliases. Recompute every score with `scripts.popularity.score_repos`. Set `updated` to the current UTC second strictly later than the faulty publication, since clients reject older versions. If coverage cannot be recovered, collect again before publishing. Correct affected history only from verified fresh observations. Run the offline checks above, review and publish the corrected files on main, verify Raw, then re-enable the schedule.

## Attribution

[Awesome FM-1 licenses](LICENSE.md) cover original code under MIT and original reviewed metadata under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). When reusing the metadata, credit [Awesome FM-1 contributors](https://github.com/ekim-pl/awesome-fm1), link to the license and indicate changes. External catalogs retain their own terms.

Catalog format reference: [The Firmware Hub](https://thefirmwarehub.com/). The installation catalog combines reviewed publisher records and automatically inspected packages. The discovery feed and inventory include attribution for upstream-derived metadata. Firmware, artwork and publisher descriptions remain their authors' work. Listing a download URL does not grant permission to redistribute its binary. No license is asserted here for third-party firmware.

### Acknowledgments

- Thank you to Sven (zvenson) and The Firmware Hub contributors for maintaining the catalog that Awesome FM-1 mirrors and uses as a format reference. [The Firmware Hub](https://thefirmwarehub.com/) · [Catalog terms](https://thefirmwarehub.com/kb/#catalog)
- Thank you to David Konsumer (konsumer) and the Mutant Cloud contributors for publishing the catalog behind our FM-1 and SMK-37 package index. [Mutant Cloud](https://mutant.cloud/) · [Source repository](https://github.com/konsumer/mutantcloud)
- Thank you to M-VAVE for publishing the firmware behind our OPEN and factory feeds, and to 2bbb and aroum for maintaining the collections we use to discover community projects. [M-VAVE OPEN](https://open.m-vave.com/) · [SMK-37 firmware repository](https://github.com/m-vave/smk37_open) · [2bbb's collection](https://github.com/2bbb/fm1-firmware-collection) · [aroum's directory](https://github.com/aroum/fm1-custom-fw)
- Thank you to Julius Vitkauskas (jvitkauskas) and the contributors to M-Flasher and m-bootloader for building firmware installation, backup and recovery tools for the community. [M-Flasher](https://github.com/jvitkauskas/m-flasher) · [m-bootloader](https://github.com/jvitkauskas/m-bootloader)

Thank you to all the firmware authors, maintainers, testers, musicians and everyone in the FM-1 and SMK-37 community who shares releases, writes guides, reports problems or helps others get started. The [firmware directory](#firmware-directory) credits individual publishers, and the [repository documentation](docs/firmware-repository.md#licensing-and-external-sources) records where each feed gets its data.
