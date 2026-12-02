"""Interactive text-only Milestone 1 demonstration."""

from __future__ import annotations

import asyncio
import logging

from backend.assistant import AssistantCore
from backend.commands import CommandRouter
from backend.config import Settings
from backend.devices import SimulatedLight, VerifiedLightGroup
from backend.devices.wiz import WizLightDevice


async def run() -> None:
    settings = Settings.from_env()
    logging.basicConfig(level=settings.log_level)
    if settings.device_backend == "wiz":
        devices = [
            WizLightDevice(
                f"bedroom-{index}",
                ip,
                signing_key=settings.wiz_udp_signing_key,
            )
            for index, ip in enumerate(settings.wiz_bulb_ips, start=1)
        ]
    else:
        devices = [SimulatedLight("bedroom-left"), SimulatedLight("bedroom-right")]
    lights = VerifiedLightGroup(devices)
    assistant = AssistantCore(CommandRouter(settings.wake_word), lights)

    print("Smart-room simulator ready. Type a lighting command or 'quit'.")
    while True:
        command = await asyncio.to_thread(input, "> ")
        if command.strip().lower() in {"quit", "exit"}:
            break
        print(await assistant.handle_text(command))


if __name__ == "__main__":
    asyncio.run(run())
