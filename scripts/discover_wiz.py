"""Discover WiZ lights without changing their state or writing configuration."""

from __future__ import annotations

import argparse
import asyncio

from pywizlight.discovery import discover_lights


async def run(broadcast: str, wait: float) -> int:
    lights = await discover_lights(broadcast_space=broadcast, wait_time=wait)
    if not lights:
        print("No WiZ lights responded.")
        return 1
    for index, light in enumerate(sorted(lights, key=lambda item: item.ip), start=1):
        print(f"WIZ_BULB_{index}_IP={light.ip}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--broadcast", default="255.255.255.255")
    parser.add_argument("--wait", type=float, default=5.0)
    args = parser.parse_args()
    return asyncio.run(run(args.broadcast, args.wait))


if __name__ == "__main__":
    raise SystemExit(main())

