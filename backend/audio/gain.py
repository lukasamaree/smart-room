"""Apply microphone gain while preserving peaks in loud input."""

import numpy as np


def amplified_pcm16(data: bytes, gain: float) -> np.ndarray:
    samples = np.frombuffer(data, dtype="<i2").astype(np.float32) / 32768.0
    peak = float(np.max(np.abs(samples), initial=0))
    return samples * min(gain, 1 / peak) if peak else samples
