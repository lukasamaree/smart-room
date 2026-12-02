# Architecture

The intended flow is:

`I2S microphone -> ESP32 -> LAN audio receiver -> wake word -> VAD/STT -> deterministic router -> device controller -> state verification -> local TTS`

Only the router-through-verification slice exists today, using simulated lights and text responses. Each boundary is kept separate so audio and physical device adapters can be added without changing command policy.

## Decisions

- The ESP32 will capture and transmit audio only; expensive speech processing stays on the local computer.
- Audio target format is 16 kHz, mono, signed 16-bit PCM. Native microphone format conversion must be validated after identifying the microphone.
- A persistent TCP stream is the provisional transport: it has low overhead, ordered delivery, and straightforward bounded buffering. A small versioned stream header/framing protocol will be defined with firmware; this decision can change if measurement reveals a problem.
- Initial actions use a deterministic allowlist. Generated text is never evaluated as Python or shell code.
- Device success requires a separate state read-back. Group results retain per-device outcomes.
- Initial speech is half-duplex: input processing pauses during TTS to reduce self-triggering.
- Raw audio is held only in bounded memory buffers and is not saved by default.

