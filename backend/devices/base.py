"""Reusable device contracts and structured execution results."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol


class DeviceError(RuntimeError):
    """An expected device communication or response failure."""


@dataclass(frozen=True)
class DeviceResult:
    device_id: str
    requested_on: bool
    verified_on: bool | None
    success: bool
    error: str | None = None


@dataclass(frozen=True)
class GroupResult:
    requested_on: bool
    devices: tuple[DeviceResult, ...]

    @property
    def succeeded(self) -> int:
        return sum(result.success for result in self.devices)

    @property
    def total(self) -> int:
        return len(self.devices)

    @property
    def success(self) -> bool:
        return bool(self.devices) and self.succeeded == self.total


class LightDevice(Protocol):
    device_id: str

    async def supported_scenes(self) -> set[str]: ...

    async def activate_scene(self, name: str) -> bool:
        """Apply a supported scene and verify it is active."""

    async def set_color(self, rgb: tuple[int, int, int], brightness: int | None = None) -> None: ...

    async def get_color_settings(self): ...

    async def get_color(self) -> tuple[int, int, int] | None:
        """Read the active static RGB value, or None when unavailable."""

    async def set_power(self, on: bool) -> None:
        """Request a power state. This alone is not proof of success."""

    async def get_power(self) -> bool:
        """Read the device state for verification."""
