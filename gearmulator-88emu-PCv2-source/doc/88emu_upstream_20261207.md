# 88emuPlayer — upstream update, 2026-12-07

Windows x64 VST3 instrument. This build integrates 88emu and its required CPU,
custom-chip, LCD and JIT dependencies from upstream commit
[`2ab95b6a98ec7af914bc26897287e20ec93aa475`](https://github.com/dsp56300/gearmulator/commit/2ab95b6a98ec7af914bc26897287e20ec93aa475).
The rest of the project and its pinned third-party dependencies have not been
replaced with the complete upstream repository.

The update includes PRO-E and NU-20B device code, CPU/chip emulation changes,
SC-880 display assets and LCD font improvements. It retains four VST3 MIDI
input buses, standard per-channel Program Change metadata, the VSTHost raw-PC
compatibility path and per-event diagnostic logging. Existing model enum IDs
and plugin identity are preserved. Building now requires C++20.

## Installation

Exit the host, install the entire `88emuPlayer.vst3` folder, rescan plugins and
create a new instance. A 32-bit host needs an appropriate 64-bit bridge.
Supply your own ROMs in the existing 88emuPlayer data directory; no ROM is bundled.

Route MIDI file ports to the corresponding VST3 input buses A–D in the host.
The plugin cannot reconstruct port identifiers that a player or bridge has
already merged into bus A. Select SC-8850 to use all four hardware groups.

## Normal and diagnostic builds

The normal build does not write MIDI traces. The separate Debug package is an
optimized diagnostic build with synchronous per-event logging, without requiring
the MSVC Debug CRT. Both packages have the same plugin identity.

The diagnostic log, `88emu-midi.log`, appears beside the outer `.vst3` folder.
Use a writable directory. `EMU88_MIDI_TRACE_PATH`, set before starting the host,
can override the path. Return to the normal build after collecting a reproduction
because logging can affect real-time performance.

## Validation and limits

SC-8850 ROM tests passed for four-port audio, CC7 isolation, 8,384 distinct MIDI
parameter mappings, standard program metadata and plugin-state round-trip.
The supplied Melt MIDI fixture's 29 PCs and 112 SysEx messages matched byte-for-byte
and port-for-port through both standard and raw PC paths. Four-port duplicate,
multi-point PC and detached-controller CC/pitch-bend tests also passed.

New device firmware, including PRO-E and NU-20B, was not runtime-tested with ROMs.
Trace delivery means submission to the emulator queue; it does not prove that
firmware applied every SysEx setting. Full hardware RAM/controller state remains
outside plugin-state serialization. Send initialization MIDI when reopening projects.

The source workspace contains the integration manifest at
`doc/88emu_upstream_20261207.json`; this package includes it as `upstream.json`.
Verification summaries are under `verification/`. The main project's license is
included as `LICENSE.md`.
