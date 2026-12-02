"""Private, on-device spoken responses on macOS."""

from __future__ import annotations

import subprocess


class MacOSTextToSpeech:
    def __init__(self, voice: str = "Samantha") -> None:
        self.voice = voice

    def speak(self, text: str) -> None:
        subprocess.run(
            ["say", "-v", self.voice, text],
            check=True,
            timeout=20,
        )
