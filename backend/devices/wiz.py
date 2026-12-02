"""Local WiZ light adapter with bounded retries and timeouts."""

from __future__ import annotations

import asyncio
from typing import Any

from .base import DeviceError
from backend.commands.scenes import BUILT_INS


class WizLightDevice:
    def __init__(
        self,
        device_id: str,
        ip: str,
        *,
        timeout_seconds: float = 3.0,
        retries: int = 2,
        signing_key: str | None = None,
        client: Any | None = None,
    ) -> None:
        if retries < 1:
            raise ValueError("retries must be at least 1")
        self.device_id = device_id
        self.ip = ip
        self.timeout_seconds = timeout_seconds
        self.retries = retries
        if client is None:
            try:
                from pywizlight import wizlight
            except ImportError as exc:
                raise RuntimeError(
                    "The WiZ backend requires: python -m pip install -r requirements.txt"
                ) from exc
            client = wizlight(ip, signing_key=signing_key)
        self._client = client

    async def _bounded(self, operation: str, call: Any) -> Any:
        last_error: BaseException | None = None
        for attempt in range(self.retries):
            try:
                return await asyncio.wait_for(call(), timeout=self.timeout_seconds)
            except asyncio.CancelledError:
                raise
            except Exception as exc:
                last_error = exc
                if attempt + 1 < self.retries:
                    await asyncio.sleep(0.1 * (attempt + 1))
        detail = str(last_error) if last_error else "unknown error"
        raise DeviceError(f"{self.device_id} {operation} failed: {detail}") from last_error

    async def set_power(self, on: bool) -> None:
        method = self._client.turn_on if on else self._client.turn_off
        await self._bounded("power request", method)

    async def set_color(self, rgb: tuple[int, int, int], brightness=None) -> None:
        from pywizlight import PilotBuilder

        level = None if brightness is None else round(255 * brightness / 100)
        pilot = PilotBuilder(rgbww=(*rgb, 0, 0), brightness=level)
        await self._bounded("color request", lambda: self._client.turn_on(pilot))

    async def get_color(self):
        color, _ = await self.get_color_settings()
        return color

    async def get_color_settings(self):
        states = await self._bounded("color query", self._client.updateState)
        for state in states or ():
            if (state and state.get_state() and not state.get_scene_id()
                    and not state.get_colortemp() and not state.get_warm_white()
                    and not state.get_cold_white()):
                level = state.get_brightness()
                return state.get_rgb(), None if level is None else round(level * 100 / 255)
        return None, None

    async def get_power(self) -> bool:
        states = await self._bounded("state query", self._client.updateState)
        if not states:
            raise DeviceError(f"{self.device_id} returned no state")
        for state in states:
            if state is not None:
                value = state.get_state()
                if value is not None:
                    return bool(value)
        raise DeviceError(f"{self.device_id} returned an invalid power state")

    async def supported_scenes(self) -> set[str]:
        names = await self._bounded("scene discovery", self._client.getSupportedScenes)
        return BUILT_INS.keys() & names

    async def activate_scene(self, name: str) -> bool:
        from pywizlight import PilotBuilder

        if name not in await self.supported_scenes():
            return False
        number = BUILT_INS[name]
        pilot = PilotBuilder(scene=number)
        await self._bounded("scene request", lambda: self._client.turn_on(pilot))
        states = await self._bounded("scene query", self._client.updateState)
        return any(state and state.get_state() and state.get_scene_id() == number
                   for state in states or ())
