# Hardware status and verification checklist

## Known inventory

- Inland ESP32 Core Board using ESP-WROOM-32 and CP2102 USB serial
- Adroit I2S microphone module (exact chipset and breakout labels unknown)
- Two Philips Smart LED Connected by WiZ A19 bulbs
- Breadboard, jumper wires, LEDs, and 220-ohm resistors
- Apple Silicon Mac and a spare Intel i3-8130U/8 GB computer

## Information required before physical work

Photograph or transcribe the markings on:

1. the front and back of the microphone breakout, including every pin label and chipset marking;
2. both sides of the ESP32 board, including printed GPIO labels and whether headers are installed;
3. the exact WiZ bulb model/firmware shown in the WiZ app.

Also confirm whether the microphone and ESP32 already have soldered header pins. Without headers, reliable breadboard connections may require headers and soldering; loose wire contact is not suitable for continuous I2S capture.

## Safety constraints

- ESP32 GPIO is 3.3 V logic. Never apply a 5 V signal to a GPIO.
- Do not use the starter-kit relay with household mains.
- Do not publish wiring until the I2S breakout pinout is verified.
- Power off and unplug USB before changing breadboard wiring.

No additional hardware is proven necessary yet. A separate speaker is not needed initially because responses will use the computer audio output.

## Current physical blockers

- Microphone/ESP32 wiring remains blocked on clear front/back photos or exact model and pin-label information. Software cannot safely infer those electrical details.

## WiZ validation

Both bulbs were discovered and passed verified group off/on control on December 1, 2026. On December 2, the local-integration signing key was configured and both bulbs passed another signed off/on test with local communication set to **Only verified controls**. The secret key and device addresses are excluded from Git.
