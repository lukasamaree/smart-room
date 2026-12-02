"""Deterministic, side-effect-free command recognition."""

from __future__ import annotations

from enum import Enum
import re


class Intent(str, Enum):
    LIGHTS_ON = "lights_on"
    LIGHTS_OFF = "lights_off"
    UNKNOWN = "unknown_command"


class CommandRouter:
    """Recognize only the deliberately small lighting command grammar."""

    _FILLER_WORDS = {"the", "bedroom", "my", "please", "all", "both"}
    _LIGHT_WORDS = {"light", "lights"}
    _VERB_PHRASES = {
        ("on",): Intent.LIGHTS_ON,
        ("off",): Intent.LIGHTS_OFF,
        ("turn", "on"): Intent.LIGHTS_ON,
        ("turn", "off"): Intent.LIGHTS_OFF,
        ("switch", "on"): Intent.LIGHTS_ON,
        ("switch", "off"): Intent.LIGHTS_OFF,
    }

    def __init__(self, wake_word: str = "hey freddie") -> None:
        self._wake_words = tuple(self.normalize(wake_word).split())

    @staticmethod
    def normalize(text: str) -> str:
        return " ".join(re.findall(r"[a-z0-9]+", text.lower()))

    def route(self, text: str) -> Intent:
        words = self.normalize(text).split()
        if self._wake_words and tuple(words[: len(self._wake_words)]) == self._wake_words:
            words = words[len(self._wake_words) :]
        if not words or not self._LIGHT_WORDS.intersection(words):
            return Intent.UNKNOWN

        # Strip only explicitly allowed nouns/fillers, leaving a small verb phrase.
        action_words = tuple(
            word
            for word in words
            if word not in self._FILLER_WORDS and word not in self._LIGHT_WORDS
        )
        return self._VERB_PHRASES.get(action_words, Intent.UNKNOWN)
