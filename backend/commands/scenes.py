"""Canonical built-in WiZ names from the pinned device library."""

from dataclasses import dataclass
from pywizlight.scenes import SCENES


BUILT_INS = {name: number for number, name in SCENES.items()
             if not name.startswith("Custom Mode ")}


@dataclass(frozen=True)
class ActivateScene:
    name: str


def scene_named(text: str) -> ActivateScene | None:
    key = text.lower().replace("-", " ").replace(" ", "")
    for name in BUILT_INS:
        if name.lower().replace("-", "").replace(" ", "") == key:
            return ActivateScene(name)
    return None
