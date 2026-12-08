# Firmware source proposal

- Project name: FM1-xchord
- Short description: Chord and scale MIDI controller for the M-VAVE FM-1. The keys light the scale and every key plays a chord (complexity, inversion, octave and sus per key) or a single note, over USB MIDI and Bluetooth LE MIDI at once. 16-step sequencer with chords or notes, length, velocity and a CC per step; strum, velocity modes, CC knob banks, 16 presets and a small built-in preview sound (EPIANO / DUBSTAB / PAD).
- Author / publisher: XRCST (GitHub: xrcstrecords)
- Project website: https://xrcstrecords.github.io/fm1-xchord/
- Package URL and/or repository URL:
  - Repository: https://github.com/xrcstrecords/fm1-xchord
  - Release: https://github.com/xrcstrecords/fm1-xchord/releases/tag/v0.4.3 (assets `xchord-0.4.3.fwsc`, `xchord.dock`, `SHA256SUMS`)
- Release / version (if known): 0.4.3 (beta)
- FM-1 compatibility evidence (or "unknown"): Tested in the FM-1 emulator (fm1-emu), standalone and inside fm1-dock 1.0.1. Not yet tested on hardware. Saves need the original flash chip (JEDEC 856014).
- Your relationship to the project (author, user, or other): author
- Additional notes (beta status, license, installation docs, etc.):
  - License: GPL-3.0-only.
  - Beta. Standalone firmware package identity `FM-1_8000403`; also published as an fm1-dock add-on (`xchord.dock`, module version 404, for fm1-dock 1.0.1 and later).
  - Web installer: https://xrcstrecords.github.io/fm1-xchord/install.html
  - Try in the browser (fm1-emu): https://xrcstrecords.github.io/fm1-xchord/try.html
  - `fmhub.json` and `firmware.json` are at the repository root.
  - Credits: platform from AMBx (a fork of Charles Vestal's AMB-1) on Felucca (Leo Kuroshita, Hügelton Instruments); Bluetooth MIDI from Optimist (w0ts); key sensing from Velo; web installer from fm1-dock (Joakim Eriksson). No third-party sounds or samples.
