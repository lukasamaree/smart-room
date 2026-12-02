# Local Smart Room Assistant

This directory contains an isolated, local-first smart-room project. It does not modify or depend on the existing RunPod mobile application in the parent directory.

## Current status

The local voice-to-light path is implemented on macOS:

- deterministic routing for lighting power commands;
- explicit device and group-result interfaces;
- a simulated two-light controller with read-back verification and partial-failure reporting;
- an explicit assistant state machine that returns to `IDLE` after success, rejection, or failure;
- standard-library automated tests;
- configuration and hardware/setup documentation.
- local WiZ discovery plus a real WiZ adapter with bounded retries, timeouts, and read-back verification.
- local `Hey Freddie` wake-word detection with Sherpa-ONNX;
- local in-memory English transcription with faster-whisper `tiny.en`;
- macOS on-device spoken responses and a short, silence-bounded command window.

Both physical WiZ bulbs have passed signed local group-control tests with per-device state verification. The MacBook microphone has passed a privacy-safe 16 kHz mono capture test. Model files, raw audio, secrets, and physical addresses are not committed. The simulator remains the committed default.

## Run the voice assistant

Install the pinned dependencies and approved local models once:

```bash
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m scripts.setup_speech_models
```

Set the Mac microphone input volume high enough to hear normal speech (the initial live test found 44%). Then load the private WiZ configuration and start Freddie:

```bash
set -a
source .env
set +a
.venv/bin/python -u -m scripts.run_voice_assistant
```

Say `Hey Freddie`, wait for `Yes?`, then say `turn on the lights` or `turn off the lights`. Press `Ctrl+C` to stop. Audio is processed in memory and discarded. An unclear or unsupported transcript performs no physical action.

## Try the safe text prototype

Use the provisioned Python 3.12 environment:

```bash
cd smart-room
.venv/bin/python -m backend.main
```

Try `lights on`, `switch off the lights`, or an unsupported phrase. Type `quit` to exit.

## Run tests

```bash
cd smart-room
.venv/bin/python -m unittest discover -s tests -v
```

## Test the MacBook microphone

This displays signal levels and discards every audio block without writing a recording:

```bash
.venv/bin/python -u -m scripts.test_microphone \
  --device "MacBook Pro Microphone" --seconds 6
```

## Physical WiZ validation

On December 1, 2026, both bulbs were discovered and passed an `on -> off -> on` group test. On December 2, signed control passed another verified group test with WiZ local communication set to **Only verified controls**. Every requested state was independently read back and verified. The signing key and LAN addresses exist only in the ignored local `.env`.
