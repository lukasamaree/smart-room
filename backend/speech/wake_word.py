"""Streaming local wake-word detection using Sherpa-ONNX."""

from __future__ import annotations

from pathlib import Path
import re
from tempfile import NamedTemporaryFile
from typing import Any

import numpy as np


class SherpaWakeWordDetector:
    @classmethod
    def for_phrase(cls, model_dir: Path, phrase: str):
        from sherpa_onnx import text2token

        phrase = " ".join(phrase.upper().split())
        if not re.fullmatch(r"[A-Z]+(?: [A-Z]+)*", phrase):
            raise ValueError("Wake phrase must contain English words")
        tokens = text2token([phrase], tokens=str(model_dir / "tokens.txt"),
                            tokens_type="bpe", bpe_model=str(model_dir / "bpe.model"))
        if not tokens or not tokens[0]:
            raise ValueError(f"Cannot encode wake phrase {phrase!r}")
        with NamedTemporaryFile(mode="w", encoding="utf-8") as keywords:
            keywords.write(" ".join(tokens[0]) + " :2.0 #0.10 @" + phrase.replace(" ", "_") + "\n")
            keywords.flush()
            return cls(model_dir, Path(keywords.name))

    def __init__(
        self,
        model_dir: Path,
        keywords_file: Path,
        *,
        num_threads: int = 2,
        input_gain: float = 8.0,
        spotter: Any | None = None,
    ) -> None:
        if input_gain <= 0:
            raise ValueError("input gain must be positive")
        self.sample_rate = 16_000
        self.input_gain = input_gain
        if spotter is None:
            import sherpa_onnx

            def model_file(pattern: str) -> str:
                matches = sorted(model_dir.glob(pattern))
                if len(matches) != 1:
                    raise FileNotFoundError(
                        f"Expected one wake model file matching {pattern!r} in {model_dir}"
                    )
                return str(matches[0])

            spotter = sherpa_onnx.KeywordSpotter(
                tokens=str(model_dir / "tokens.txt"),
                encoder=model_file("encoder-*-chunk-16-*.int8.onnx"),
                decoder=model_file("decoder-*-chunk-16-left-64.onnx"),
                joiner=model_file("joiner-*-chunk-16-*.int8.onnx"),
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
        samples = np.clip(samples * self.input_gain, -1.0, 1.0)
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
