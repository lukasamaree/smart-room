"""Local WiZ light adapter with bounded retries and timeouts."""

from __future__ import annotations

import asyncio
from typing import Any

from .base import DeviceError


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
