"""Streaming local wake-word detection using Sherpa-ONNX."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import numpy as np


class SherpaWakeWordDetector:
    def __init__(
        self,
        model_dir: Path,
        keywords_file: Path,
        *,
        num_threads: int = 2,
        spotter: Any | None = None,
    ) -> None:
        self.sample_rate = 16_000
        if spotter is None:
            import sherpa_onnx

            spotter = sherpa_onnx.KeywordSpotter(
                tokens=str(model_dir / "tokens.txt"),
                encoder=str(
                    model_dir
                    / "encoder-epoch-13-avg-2-chunk-8-left-64.int8.onnx"
                ),
                decoder=str(
                    model_dir / "decoder-epoch-13-avg-2-chunk-8-left-64.onnx"
                ),
                joiner=str(
                    model_dir
                    / "joiner-epoch-13-avg-2-chunk-8-left-64.int8.onnx"
                ),
                keywords_file=str(keywords_file),
                num_threads=num_threads,
                provider="cpu",
            )
        self._spotter = spotter
        self._stream = self._spotter.create_stream()

    def process_pcm16(self, data: bytes) -> str | None:
        if len(data) % 2:
            raise ValueError("PCM16 data must contain complete 16-bit samples")
        samples = np.frombuffer(data, dtype="<i2").astype(np.float32) / 32768.0
        self._stream.accept_waveform(self.sample_rate, samples)
        while self._spotter.is_ready(self._stream):
            self._spotter.decode_stream(self._stream)
            result = self._spotter.get_result(self._stream)
            if result:
                self._spotter.reset_stream(self._stream)
                return result
        return None

    def reset(self) -> None:
        self._spotter.reset_stream(self._stream)
