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

No physical devices were discovered or changed, and no microphones, firmware, speech models, wake-word models, or audio output are active yet. The simulator is intentionally the default.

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

## Next owner-assisted step

Milestone 2 requires both WiZ bulbs powered and joined to the same LAN as the backend computer. The December 1, 2026 discovery attempt on the current `192.168.1.0/24` LAN found zero bulbs. Confirm the bulbs are online in the WiZ app and that local/LAN control and broadcast traffic are allowed, then rerun the documented discovery command. See [HARDWARE.md](HARDWARE.md) and [docs/setup.md](docs/setup.md).
