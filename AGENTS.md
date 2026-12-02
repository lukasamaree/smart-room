# Smart Room contributor notes

- Keep processing local-first and do not persist raw audio by default.
- Do not add credentials, fixed LAN addresses, or personal behavior data to source control.
- The simulated device backend must remain the default until physical devices are explicitly configured.
- Never claim a device action succeeded until a state read-back verifies it.
- Unsupported or ambiguous commands must not cause a physical action.
- Do not finalize microphone wiring until the microphone chipset, breakout labels, and ESP32 board pin labels have been physically verified.
- Do not flash hardware, install large speech models, or add cloud services without the owner's approval.
- Run `.venv/bin/python -m unittest discover -s tests -v` from this directory after backend changes.
