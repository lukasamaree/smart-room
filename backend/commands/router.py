"""Deterministic, side-effect-free command recognition."""

from __future__ import annotations

from enum import Enum
from colorsys import hsv_to_rgb, rgb_to_hsv
from dataclasses import dataclass
import json
from pathlib import Path
import re
from .lighting_palette import LEE_XYY, named_target
from .scenes import ActivateScene, scene_named


@dataclass(frozen=True)
class SetColor:
    name: str
    rgb: tuple[int, int, int]
    brightness: int | None = None


COLORS = json.loads(Path(__file__).with_name("css_colors.json").read_text())

HEX_WORDS = dict(zip("zero one two three four five six seven eight nine".split(), "0123456789"))

PERCENT_WORDS = dict(zip(
    "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split(),
    range(20),
))
for tens, word in enumerate("twenty thirty forty fifty sixty seventy eighty ninety".split(), 2):
    PERCENT_WORDS[word] = tens * 10
    for unit, digit in list(HEX_WORDS.items())[1:]:
        PERCENT_WORDS[f"{word} {unit}"] = tens * 10 + int(digit)
PERCENT_WORDS["one hundred"] = 100


def hex_digits(literal: str) -> str | None:
    if literal.startswith("#"):
        digits = literal[1:]
    elif literal.startswith("hex "):
        tokens = literal[4:].replace(",", " ").split()
        digits = "".join(HEX_WORDS.get(token, token) for token in tokens)
    else:
        return None
    return digits if re.fullmatch("[0-9a-f]{6}", digits) else None


@dataclass(frozen=True)
class DescribeHex:
    digits: str

    def describe(self) -> str:
        _, saturation, value = rgb_to_hsv(*(channel / 255 for channel in bytes.fromhex(self.digits)))
        return f"HSV saturation {saturation:.1%}, brightness {value:.1%}."


class Intent(str, Enum):
    LIST_SCENES = "list_scenes"
    LIGHTS_ON = "lights_on"
    LIGHTS_OFF = "lights_off"
    UNKNOWN = "unknown_command"


def adjusted_hex(target: str) -> SetColor | Intent:
    number_words = "|".join(PERCENT_WORDS).replace(" ", "[ -]")
    value = rf"([0-9]{{1,3}}|{number_words})\s*(?:%|percent)"
    match = re.fullmatch(
        rf"(.+?)[, ]+(?:(?:at|with) )?{value} saturation[, ]+(?:and )?{value} brightness",
        target,
    )
    if not match:
        return Intent.UNKNOWN
    digits = hex_digits(match[1])
    levels = [int(word) if word.isdigit() else PERCENT_WORDS.get(word.replace("-", " "), -1)
              for word in match.groups()[1:]]
    if not digits or any(level < 0 or level > 100 for level in levels):
        return Intent.UNKNOWN
    saturation, brightness = levels
    if brightness == 0:
        return Intent.LIGHTS_OFF
    channels = bytes.fromhex(digits)
    if len(set(channels)) == 1 and saturation:
        return Intent.UNKNOWN  # An achromatic reference has no hue to saturate.
    hue, _, _ = rgb_to_hsv(*(v / 255 for v in channels))
    rgb = tuple(round(v * 255) for v in hsv_to_rgb(hue, saturation / 100, 1))
    return SetColor(f"#{digits} at {saturation}% saturation and {brightness}% brightness", rgb, brightness)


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

    def route(self, text: str) -> Intent | SetColor | DescribeHex | ActivateScene:
        phrase = text.lower().strip().rstrip(".!").strip()
        wake = " ".join(self._wake_words)
        if wake:
            phrase = re.sub(r"^" + re.escape(wake) + r"\b[, ]*", "", phrase)
        if phrase in {"list presets", "list scenes", "list the presets", "list the scenes"}:
            return Intent.LIST_SCENES
        scene = re.fullmatch(r"(?:activate|use) (?:the )?(?:(?:preset|scene) )?([a-z -]+?)(?: (?:preset|scene))?", phrase)
        if scene:
            return scene_named(scene[1]) or Intent.UNKNOWN
        query = re.fullmatch(
            r"(?:describe |(?:what (?:is|are) the )?saturation and brightness (?:of|for) )(.+)",
            phrase.removesuffix("?"),
        )
        if query:
            digits = hex_digits(query[1])
            return DescribeHex(digits) if digits else Intent.UNKNOWN
        match = re.fullmatch(
            r"(?:please )?(?:set|make|turn|change) (?:the |my |both )?"
            r"(?:bedroom )?lights? (?:to )?(.+)", phrase
        )
        if match:
            name = match[1].strip()
            if "saturation" in name or "brightness" in name:
                return adjusted_hex(name)
            if name.startswith("hex "):
                digits = hex_digits(name)
                if digits is None:
                    return Intent.UNKNOWN
                name = "#" + digits
            key = name.replace(" ", "")
            if not name.startswith("#") and (key in COLORS or key in LEE_XYY):
                if key == "black":
                    return Intent.LIGHTS_OFF
                rgb, percent = named_target(key, COLORS.get(key))
                return SetColor(name, rgb, percent)
            hex_value = hex_digits(name)
            if hex_value:
                if hex_value == "000000":
                    return Intent.LIGHTS_OFF
                r, g, b = bytes.fromhex(hex_value)
                return SetColor(name, (r, g, b))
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
