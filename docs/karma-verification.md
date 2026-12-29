# KARMA 3.2 for M-VAVE FM-1

The [v3.2 release](https://github.com/eatyourgreensstudio-dotcom/karma-fm1/releases/tag/v3.2) by Ariel Muchnik includes `karma-3.2.fwsc` (GitHub asset 952897176). The catalog retains the original `mutant-karma` ID and points directly to this package.

On 2026-12-29, the downloaded file passed the FWSC structure and CRC checks. It identified itself as `FM-1_926` and measured 610,092 bytes. Its SHA-256 matched both the GitHub asset digest and the [copy in the tagged source tree](https://github.com/eatyourgreensstudio-dotcom/karma-fm1/blob/v3.2/docs/firmware/karma-3.2.fwsc).

```text
d74b008a02d8fa58e63a2e1e8b9577eb3bb4053f71b5f8ae6c01691b8cd341d8
```

## Flash compatibility

The [v3.2 flash ID check](https://github.com/eatyourgreensstudio-dotcom/karma-fm1/blob/v3.2/firmware/hal/fm1_flash_id.h#L9) accepts the Puya P25Q80 (`0x856014`) and UC25HQ80 (`0xB36014`). The [update loader](https://github.com/eatyourgreensstudio-dotcom/karma-fm1/blob/v3.2/firmware/loader/loader.c#L76), [project storage](https://github.com/eatyourgreensstudio-dotcom/karma-fm1/blob/v3.2/firmware/src/project.c#L848) and [recovery code](https://github.com/eatyourgreensstudio-dotcom/karma-fm1/blob/v3.2/firmware/src/recovery.c#L59) all use this check.

The publisher's recovery, OTA and loader tests passed locally. The loader test simulated an upgrade from 3.1.6 to 3.2 and verified that the application area matched the new image. It also checked that the loader refused writes to an unknown chip.

The release package booted on both flash profiles in [fm1-emu 0.6.0](https://github.com/joakimeriksson/fm1-emu/releases/tag/v0.6.0). On each profile, saving to the first empty slot in SONGS displayed `SAVED SONG 1`.

As an exception to the usual hardware evidence requirement, the catalog records support for both chips (`chip: "new"`) for this exact package based on the tagged source, loader tests and emulator results. Physical installation on either chip remains untested.

## Installation

Both FM-1 Flasher catalog parsers found one KARMA entry. The Android network client downloaded the FWSC directly from the publisher. The package passed the Flasher's SHA-256, product and MIDI plan checks. The installation policy allowed normal installation from V15 and V16 on both flash profiles without forcing it. Simulated USB MIDI transfers from each version reached 100% and matched all 610,072 payload bytes.

Back up existing work before switching firmware. FM-1 OPEN users must first restore the official V15 firmware. [Publisher's installation instructions](https://github.com/eatyourgreensstudio-dotcom/karma-fm1/tree/v3.2#install)
