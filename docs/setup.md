# Development setup

## Validated on this workspace

- macOS on Apple M2 Pro (16 GB RAM)
- Python 3.12.7 project virtual environment (Homebrew)
- System Python 3.14.0 (not used for project dependencies)
- Node.js 20.19.4 (not required by this project)
- PlatformIO Core 6.2.0 (installed through `pipx`)
- pytest: not installed
- pywizlight 0.6.7
- sounddevice 0.5.6 with Homebrew PortAudio 19.7.0

The backend passes under Python 3.12. The real WiZ adapter uses the pinned dependency in `requirements.txt`; the simulator and foundation otherwise use the standard library. Future audio dependencies still require compatibility checks before installation. No speech models have been installed.

## Foundation

```bash
cd smart-room
.venv/bin/python -m unittest discover -s tests -v
.venv/bin/python -m backend.main
```

## Milestone 2 preparation (manual approval required)

1. Put the backend computer and both WiZ bulbs on the same local network.
2. In the WiZ app, confirm both bulbs work and local/LAN control is enabled if that setting exists for the installed firmware.
3. Reserve stable IPs in the router when practical.
4. Run read-only discovery:

   ```bash
   .venv/bin/python scripts/discover_wiz.py --broadcast 192.168.1.255
   ```

5. Copy discovered addresses to an uncommitted `.env`, set `SMART_ROOM_DEVICE_BACKEND=wiz`, load it with `set -a; source .env; set +a`, and test one command while watching both bulbs. Never commit fixed LAN addresses.

An initial discovery attempt returned no lights. After the bulbs were connected in the WiZ app, discovery found both devices and a verified `on -> off -> on` group test succeeded on December 1, 2026.

The installed bulb firmware rejected unsigned writes in verified-only mode. A signing key was obtained from **Settings > Integrations > Local integrations**, stored only as `WIZ_UDP_SIGNING_KEY` in the ignored `.env`, and passed to `pywizlight`. Both bulbs then passed a signed off/on test with **Settings > Security > Local communication** set to **Only verified controls**.

Treat the signing key like a password: never print it, commit it, or include it in diagnostics. Generate a new local-integration export if compromise is suspected.

## MacBook microphone

macOS microphone permission must be enabled for Codex under **System Settings > Privacy & Security > Microphone**. Test capture without saving audio:

```bash
.venv/bin/python -u -m scripts.test_microphone \
  --device "MacBook Pro Microphone" --seconds 6
```

The December 2, 2026 test captured 16 kHz mono signed 16-bit PCM for six seconds, detected speech without clipping, and reported zero overflows. No audio was written to disk.
