# Roadmap

Complete and validate milestones in order.

## 1. Foundation — implemented

- Documentation, deterministic routing, device contracts, simulator, verified group results, state machine, and tests.

## 2. Physical WiZ control — adapter implemented, hardware validation pending

- The `pywizlight` adapter, discovery script, state read-back, retries/timeouts, and partial failure tests are implemented. Discovery found no bulbs on the current LAN; physical validation remains.

## 3. Computer-microphone voice pipeline

- Add an existing supported wake-word model, VAD, local STT, half-duplex local TTS, and latency measurements. Test independently of ESP32 hardware.

## 4. ESP32 I2S microphone

- Verify exact hardware, document safe wiring, add PlatformIO firmware, stream 16 kHz mono signed PCM, and test reconnection/bounded buffering.

## 5. End-to-end reliability

- Repeated commands, distance/noise, false wakes, network/device outages, latency, resource use, success rate, and guaranteed return to idle.

## Later ideas (not in current scope)

Local language models, richer conversation, tool calling, memory/RAG, color and brightness, TV/Roku/Spotify/computer control, schedules, environmental sensors, climate control, activity recognition, predictive learning, distributed computing, and robotics.
