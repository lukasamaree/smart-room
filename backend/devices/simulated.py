"""In-memory lights for safe development and failure testing."""

from __future__ import annotations

import asyncio
from collections.abc import Iterable

from .base import DeviceError, DeviceResult, GroupResult, LightDevice
from backend.commands.scenes import BUILT_INS


class SimulatedLight:
    def __init__(self, device_id: str, *, initial_on: bool = False) -> None:
        self.device_id = device_id
        self._on = initial_on
        self._rgb = None
        self._scene = None
        self._brightness = 100
        self.reachable = True

    async def set_color(self, rgb, brightness=None):
        await self.set_power(True)
        self._scene = None
        self._rgb = rgb
        if brightness is not None:
            self._brightness = brightness

    async def get_color_settings(self):
        return await self.get_color(), self._brightness

    async def supported_scenes(self) -> set[str]:
        await self.get_power()
        return set(BUILT_INS)

    async def activate_scene(self, name: str) -> bool:
        if name not in await self.supported_scenes():
            return False
        await self.set_power(True)
        self._rgb = None
        self._scene = name
        return await self.get_power() and self._scene == name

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

    async def common_scenes(self) -> list[str]:
        names = await asyncio.gather(*(light.supported_scenes() for light in self._lights))
        return sorted(set.intersection(*names))

    async def activate_scene(self, name: str) -> tuple[int, int]:
        async def verified(light):
            try:
                return await light.activate_scene(name)
            except (DeviceError, OSError, TimeoutError):
                return False

        results = await asyncio.gather(*(verified(light) for light in self._lights))
        return sum(results), len(results)

    async def set_color(self, rgb: tuple[int, int, int], brightness=None) -> tuple[int, int]:
        async def verified(light: LightDevice) -> bool:
            try:
                await light.set_color(rgb, brightness)
                color, dimming = await light.get_color_settings()
                return color == rgb and (brightness is None or dimming == brightness)
            except (DeviceError, OSError, TimeoutError):
                return False

        results = await asyncio.gather(*(verified(light) for light in self._lights))
        return sum(results), len(results)
