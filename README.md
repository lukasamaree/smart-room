# Local Smart Room Assistant

This directory contains an isolated, local-first smart-room project. It does not modify or depend on the existing RunPod mobile application in the parent directory.

## Current status

Milestone 1 is implemented as a safe foundation, and the unvalidated Milestone 2 adapter is present:

- deterministic routing for lighting power commands;
- explicit device and group-result interfaces;
- a simulated two-light controller with read-back verification and partial-failure reporting;
- an explicit assistant state machine that returns to `IDLE` after success, rejection, or failure;
- standard-library automated tests;
- configuration and hardware/setup documentation.
- local WiZ discovery plus a real WiZ adapter with bounded retries, timeouts, and read-back verification.

Both physical WiZ bulbs have passed signed local group-control tests with per-device state verification. The MacBook microphone has passed a privacy-safe 16 kHz mono capture test. No firmware, speech models, wake-word models, or audio output are active yet. The simulator remains the committed default; secrets and physical addresses stay only in the ignored local `.env`.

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
