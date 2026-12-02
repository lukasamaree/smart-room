"""Local faster-whisper transcription without audio persistence."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import numpy as np


class FasterWhisperTranscriber:
    def __init__(
        self,
        model_name: str = "tiny.en",
        *,
        download_root: Path = Path("models/faster-whisper"),
        input_gain: float = 8.0,
        model: Any | None = None,
    ) -> None:
        if input_gain <= 0:
            raise ValueError("input gain must be positive")
        if model is None:
            from faster_whisper import WhisperModel

            model = WhisperModel(
                model_name,
                device="cpu",
                compute_type="int8",
                download_root=str(download_root),
                local_files_only=True,
            )
        self._model = model
        self.input_gain = input_gain

    def transcribe_pcm16(self, data: bytes) -> str:
        if len(data) % 2:
            raise ValueError("PCM16 data must contain complete 16-bit samples")
        audio = np.frombuffer(data, dtype="<i2").astype(np.float32) / 32768.0
        audio = np.clip(audio * self.input_gain, -1.0, 1.0)
        segments, _ = self._model.transcribe(
            audio,
            language="en",
            beam_size=1,
            best_of=1,
            temperature=0,
            vad_filter=True,
            condition_on_previous_text=False,
        )
        return " ".join(segment.text.strip() for segment in segments).strip()
