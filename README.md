# Local Smart Room Assistant

The current milestone covers bedroom lighting power and verified audible confirmation through the Mac. See [PROGRESS.md](PROGRESS.md) for the recovered workspace and manual acceptance test.

## Current status

The local voice-to-light path is implemented on macOS:

- deterministic routing for lighting power commands;
- explicit device and group-result interfaces;
- a simulated two-light controller with read-back verification and partial-failure reporting;
- an explicit assistant state machine that returns to `IDLE` after success, rejection, or failure;
- standard-library automated tests;
- configuration and hardware/setup documentation.
- local WiZ discovery plus a real WiZ adapter with bounded retries, timeouts, and read-back verification.
- configurable local wake-word detection with Sherpa-ONNX (default `Hey Freddie`);
- local in-memory English transcription with faster-whisper `tiny.en`;
- macOS on-device spoken responses and a short, silence-bounded command window.

Both physical WiZ bulbs have passed signed local group-control tests with per-device state verification. The MacBook microphone has passed a privacy-safe 16 kHz mono capture test. Model files, raw audio, secrets, and physical addresses are not committed. The simulator remains the committed default.

## Run the voice assistant

Install the pinned dependencies and approved local models once:

```bash
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m scripts.setup_speech_models
```

From the repository root, load the private WiZ configuration and start the assistant with the provisioned Python environment (see PROGRESS.md for this Mac):

```bash
set -a
source .env
set +a
export SMART_ROOM_WAKE_WORD="hey freddie"
python -u -m scripts.run_voice_assistant
```

Say `Hey Freddie`, wait for `Yes?`, then say `turn on the lights` or `turn off the lights`. Press `Ctrl+C` to stop. Audio is processed in memory and discarded.

## Try the safe text prototype

Say `list presets` to hear the WiZ built-in scenes common to the configured bulbs.
Say `activate Sunset` or `use the Ocean preset` to apply one. Freddie checks the
active scene ID and power on each bulb. A subsequent color command returns to static color.

Ask `describe #A52A2A` or say `describe hex A five two A two A` for HSV saturation
and brightness to one decimal place. This lookup leaves the lights untouched.
HSV brightness measures the largest RGB channel as a percentage of 255.

Say "set the lights to hex zero zero eight zero zero zero at fifty percent saturation
and twenty-five percent brightness." The hex supplies the hue, saturation controls
the color mix, and brightness controls the WiZ dimmer. Use whole percentages from
0 to 100. Zero brightness turns the lights off. Gray references support zero saturation.

After the wake prompt, say `set the lights to light sky blue` or `make the lights coral`.
The local lookup table uses the 148 [CSS named colors](https://www.w3.org/TR/css-color-4/#named-colors).
The text interface also accepts six-digit RGB hex such as `set the lights to #2060ff`.
Color commands turn the lights on. Black turns them off. The physical shade depends on the LEDs.
Brown, chocolate, light red and half mustard yellow use measured daylight chromaticity and transmission from
[LEE 746](https://leefilters.com/colour/746-brown/), [156](https://leefilters.com/colour/156-chocolate/),
[182](https://leefilters.com/colour/182-light-red/) and [642](https://leefilters.com/colour/642-half-mustard-yellow/).
Other named shades use linearized CSS values. The brightest channel sets dimming and
the remaining channel ratios set hue. This estimates LED output with sRGB primaries;
the bulb's actual gamut and dimming curve require optical calibration. For literal RGB at the current brightness,
say `set the lights to hex A five two A two A` or enter `set the lights to #A52A2A`.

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
