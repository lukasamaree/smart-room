"""Dependency-free signal-level calculations for signed 16-bit PCM."""

from __future__ import annotations

from array import array
import math
import sys


def pcm16_levels(data: bytes) -> tuple[float, int]:
    """Return RMS and absolute peak for mono signed 16-bit PCM bytes."""
    if len(data) % 2:
        raise ValueError("PCM16 data must contain complete 16-bit samples")
    samples = array("h")
    samples.frombytes(data)
    if sys.byteorder != "little":
        samples.byteswap()
    if not samples:
        return 0.0, 0
    peak = max(abs(sample) for sample in samples)
    rms = math.sqrt(sum(sample * sample for sample in samples) / len(samples))
    return rms, peak

