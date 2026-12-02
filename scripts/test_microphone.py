"""Capture microphone levels in memory without recording audio to disk."""

from __future__ import annotations

import argparse
import time

import sounddevice as sd

from backend.audio import pcm16_levels


def find_input_device(name_contains: str | None) -> tuple[int | None, str]:
    if not name_contains:
        default_index = int(sd.default.device[0])
        return default_index, str(sd.query_devices(default_index)["name"])
    needle = name_contains.casefold()
    for index, device in enumerate(sd.query_devices()):
        if device["max_input_channels"] and needle in str(device["name"]).casefold():
            return index, str(device["name"])
    raise RuntimeError(f"No input device name contains {name_contains!r}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seconds", type=float, default=6.0)
    parser.add_argument("--device", help="case-insensitive part of the input name")
    args = parser.parse_args()
    if args.seconds <= 0:
        parser.error("--seconds must be positive")

    device_index, device_name = find_input_device(args.device)
    sample_rate = 16_000
    block_size = 1_600
    blocks = max(1, round(args.seconds * sample_rate / block_size))
    highest_rms = 0.0
    highest_peak = 0
    overflows = 0

    print(f"Input: {device_name}")
    print("Speak normally now. Audio stays in memory and is discarded.")
    with sd.RawInputStream(
        samplerate=sample_rate,
        blocksize=block_size,
        device=device_index,
        channels=1,
        dtype="int16",
    ) as stream:
        started = time.monotonic()
        for block_number in range(1, blocks + 1):
            data, overflowed = stream.read(block_size)
            rms, peak = pcm16_levels(bytes(data))
            highest_rms = max(highest_rms, rms)
            highest_peak = max(highest_peak, peak)
            overflows += int(overflowed)
            meter = "#" * min(40, round(40 * peak / 32767))
            print(f"{block_number:02d}/{blocks:02d} peak={peak:5d} {meter}")
        elapsed = time.monotonic() - started

    print(
        f"Result: duration={elapsed:.2f}s max_rms={highest_rms:.0f} "
        f"max_peak={highest_peak} overflows={overflows}"
    )
    if highest_peak < 100:
        print("FAIL: no meaningful microphone signal detected")
        return 1
    if highest_peak >= 32_760:
        print("WARN: signal clipped; increase distance or reduce input gain")
    else:
        print("PASS: microphone signal detected without clipping")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

