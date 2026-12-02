# Development progress

Built-in WiZ presets are available through voice and text. Live capability discovery
returned 38 shared modes for the two bedroom bulbs. Automated tests cover listing,
activation, offline bulbs, unsupported names and incorrect scene read-back. Physical
playback is ready for a user-selected preset.

Spoken and typed hex commands can now specify saturation and dimmer percentages together.
The existing group controller verifies the resulting RGB and dimmer settings.

Hex lookup now reports HSV saturation and brightness locally for every six-digit RGB value.
The voice and text paths share the lookup. Tests cover black, white and chromatic examples.

## Brightness-aware lighting

Superseded the hand-tuned brown with LEE filter data. Four measured lighting targets and
the remaining CSS names now request explicit dimming. Read-back verifies both RGB and
dimmer level. Literal hex preserves the current brightness. Room appearance still needs visual evaluation.
The first live group attempt failed verification. On retry both bulbs confirmed
RGB (255, 99, 2) and 3% dimming for brown. All 32 automated tests passed.

## Brown preset

Both bulbs reported CSS brown (165, 42, 42) at full brightness when the room looked pink.
The spoken name now selects a lower-output warm RGB mix. Literal hex requests, including
six digits spoken after "hex", bypass the preset. Visual calibration needs user feedback.

## Background music

Wake detection and transcription now limit gain at loud peaks. Command capture uses recent pre-wake sound levels and keeps the first block after the prompt. Synthetic level tests cover beats and peak preservation. Live recognition and false triggers with music still need room testing.

## Named lighting colors

Added offline CSS color lookup, hex input, and per-bulb RGB read-back to the voice and text paths. Simulator tests cover full and partial success. Live color appearance and read-back on both installed bulbs await a spoken trial.

## December 2, 2026

Recovered 47 tracked files and the project history through `803e1ef` from the separate Desktop checkout. The active workspace had an unborn main branch. Its GitHub remote advertised zero branch heads during recovery.

1. Foundation passes automated tests for routing, simulated devices, state verification and partial failures.
2. Physical lighting has recorded signed group on/off read-back results for both bulbs. Individual physical trials and an offline-bulb trial still need observations.
3. The Mac voice prototype accepts a configurable wake phrase. This checkpoint aligns detection and routing with the default Hey Freddie. All 26 unit tests passed on Python 3.12.7. Both models loaded offline and the detector processed silence. A live spoken trial is pending.
4. ESP32 capture awaits microphone chipset, header, board label and native sample-format verification. PlatformIO Core 6.2.0 is available.

## Resume on this Mac

The active checkout reuses the original ignored models, private environment file and provisioned Python environment. Keep the original Desktop checkout in place. From the active project root, run:

```sh
source ~/Desktop/run_pod/smart-room/.venv/bin/activate
python -m unittest discover -s tests -v
set -a
source .env
set +a
export SMART_ROOM_WAKE_WORD="hey freddie"
python -u -m scripts.run_voice_assistant
```

Say Hey Freddie, wait for the prompt, then ask for lights off. Observe both bulbs and the audible result. Repeat for lights on to verify the assistant resumed listening. Record successes, failures and latency before moving on to ESP32 capture. Continuous single-utterance commands still need capture work.
