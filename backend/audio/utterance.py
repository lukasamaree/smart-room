"""In-memory speech segmentation for short voice commands."""

from __future__ import annotations

from collections import deque

from .levels import pcm16_levels


class SpeechSegmenter:
    """Collect a command after speech starts and finish on trailing silence."""

    def __init__(
        self,
        *,
        speech_rms: float,
        blocks_per_second: int = 10,
        pre_roll_seconds: float = 0.3,
        trailing_silence_seconds: float = 0.8,
        max_seconds: float = 6.0,
    ) -> None:
        if speech_rms <= 0 or blocks_per_second <= 0:
            raise ValueError("speech threshold and block rate must be positive")
        self.speech_rms = speech_rms
        self._pre_roll = deque(maxlen=max(1, round(pre_roll_seconds * blocks_per_second)))
        self._silence_limit = max(1, round(trailing_silence_seconds * blocks_per_second))
        self._block_limit = max(1, round(max_seconds * blocks_per_second))
        self._audio: list[bytes] = []
        self._silent_blocks = 0
        self.started = False

    def add(self, data: bytes) -> bytes | None:
        rms, _ = pcm16_levels(data)
        is_speech = rms >= self.speech_rms
        if not self.started:
            self._pre_roll.append(data)
            if not is_speech:
                return None
            self.started = True
            self._audio.extend(self._pre_roll)
        else:
            self._audio.append(data)

        self._silent_blocks = 0 if is_speech else self._silent_blocks + 1
        if self._silent_blocks >= self._silence_limit or len(self._audio) >= self._block_limit:
            return b"".join(self._audio)
        return None


def speech_threshold(ambient_rms: list[float]) -> float:
    """Choose a conservative threshold from a short ambient calibration."""
    if not ambient_rms:
        raise ValueError("ambient calibration cannot be empty")
    # A lower quartile limits the influence of beats and the wake phrase.
    baseline = sorted(ambient_rms)[(len(ambient_rms) - 1) // 4]
    return max(40.0, baseline * 1.5)
