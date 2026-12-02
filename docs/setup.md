# Development setup

## Validated on this workspace

- macOS on Apple M2 Pro (16 GB RAM)
- Python 3.12.7 project virtual environment (Homebrew)
- System Python 3.14.0 (not used for project dependencies)
- Node.js 20.19.4 (not required by this project)
- PlatformIO Core 6.2.0 (installed through `pipx`)
- pytest: not installed
- pywizlight 0.6.7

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

Discovery on December 1, 2026 returned zero lights for both `192.168.1.255` and `255.255.255.255`. No bulb state was changed.
