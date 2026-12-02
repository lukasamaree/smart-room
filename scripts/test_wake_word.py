"""Listen temporarily for the configured local wake phrase; perform no action."""

from __future__ import annotations

import argparse
from pathlib import Path
import time

import sounddevice as sd
from backend.config import Settings

from backend.speech import SherpaWakeWordDetector
from scripts.test_microphone import find_input_device


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seconds", type=float, default=15.0)
    parser.add_argument("--device", default="MacBook Pro Microphone")
    args = parser.parse_args()

    model_dir = Path("models/sherpa-onnx-kws-zipformer-gigaspeech-3.3M-2024-01-01")
    phrase = Settings.from_env().wake_word
    detector = SherpaWakeWordDetector.for_phrase(model_dir, phrase)
    device_index, device_name = find_input_device(args.device)
    sample_rate = 16_000
    block_size = 1_280  # Sherpa processes multiples of 80 ms efficiently.
    deadline = time.monotonic() + args.seconds

    print(f"Input: {device_name}", flush=True)
    print(f'Say "{phrase.title()}". Listening for detection only.', flush=True)
    with sd.RawInputStream(
        samplerate=sample_rate,
        blocksize=block_size,
        device=device_index,
        channels=1,
        dtype="int16",
    ) as stream:
        while time.monotonic() < deadline:
            data, overflowed = stream.read(block_size)
            if overflowed:
                print("Warning: microphone input overflow", flush=True)
            keyword = detector.process_pcm16(bytes(data))
            if keyword:
                print(f"DETECTED: {keyword}", flush=True)
                return 0
    print("NOT DETECTED", flush=True)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
