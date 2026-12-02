"""In-memory lights for safe development and failure testing."""

from __future__ import annotations

import asyncio
from collections.abc import Iterable

from .base import DeviceError, DeviceResult, GroupResult, LightDevice


class SimulatedLight:
    def __init__(self, device_id: str, *, initial_on: bool = False) -> None:
        self.device_id = device_id
        self._on = initial_on
        self._rgb = None
        self.reachable = True

    async def set_color(self, rgb):
        await self.set_power(True)
        self._rgb = rgb

    async def get_color(self):
        return self._rgb if await self.get_power() else None

    async def set_power(self, on: bool) -> None:
        await asyncio.sleep(0)
        if not self.reachable:
            raise DeviceError(f"{self.device_id} is unreachable")
        self._on = on

    async def get_power(self) -> bool:
        await asyncio.sleep(0)
        if not self.reachable:
            raise DeviceError(f"{self.device_id} is unreachable")
        return self._on


class VerifiedLightGroup:
    """Execute group operations and verify every light independently."""

    def __init__(self, lights: Iterable[LightDevice]) -> None:
        self._lights = tuple(lights)
        ids = [light.device_id for light in self._lights]
        if not ids or len(ids) != len(set(ids)):
            raise ValueError("A light group needs unique, non-empty device IDs")

    async def _set_and_verify(self, light: LightDevice, on: bool) -> DeviceResult:
        try:
            await light.set_power(on)
            verified = await light.get_power()
            if verified != on:
                return DeviceResult(
                    light.device_id,
                    on,
                    verified,
                    False,
                    "state verification did not match the request",
                )
            return DeviceResult(light.device_id, on, verified, True)
        except (DeviceError, OSError, TimeoutError) as exc:
            return DeviceResult(light.device_id, on, None, False, str(exc))

    async def set_power(self, on: bool) -> GroupResult:
        results = await asyncio.gather(
            *(self._set_and_verify(light, on) for light in self._lights)
        )
        return GroupResult(on, tuple(results))

    async def set_color(self, rgb: tuple[int, int, int]) -> tuple[int, int]:
        async def verified(light: LightDevice) -> bool:
            try:
                await light.set_color(rgb)
                return await light.get_color() == rgb
            except (DeviceError, OSError, TimeoutError):
                return False

        results = await asyncio.gather(*(verified(light) for light in self._lights))
        return sum(results), len(results)
