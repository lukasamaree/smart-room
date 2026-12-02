# Wiring status

Wiring is intentionally not finalized.

The label "Adroit I2S microphone" is insufficient to safely select power, clock, word-select, and data pins or to determine its sample width/channel behavior. Before wiring, capture clear photos of both sides of the module and the ESP32, or provide the exact part number and every printed pin label.

After verification, this document will record:

- microphone VCC requirements and ground;
- ESP32 `BCLK`, `WS/LRCLK`, and `SD` GPIO assignments;
- left/right channel-select behavior;
- native bit depth, sample alignment, and conversion to signed 16-bit PCM;
- a breadboard diagram and first-power-up checks.

Never connect a 5 V logic output to an ESP32 GPIO. Do not use the relay for mains switching.

