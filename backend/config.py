"""Configuration loaded from environment variables without third-party packages."""

from __future__ import annotations

from dataclasses import dataclass
from ipaddress import ip_address
import os


@dataclass(frozen=True)
class Settings:
    device_backend: str = "simulated"
    wake_word: str = "hey freddie"
    listen_timeout_seconds: float = 8.0
    log_level: str = "INFO"
    wiz_bulb_ips: tuple[str, ...] = ()
    wiz_udp_signing_key: str | None = None

    @classmethod
    def from_env(cls) -> "Settings":
        backend = os.getenv("SMART_ROOM_DEVICE_BACKEND", "simulated").strip().lower()
        if backend not in {"simulated", "wiz"}:
            raise ValueError("SMART_ROOM_DEVICE_BACKEND must be 'simulated' or 'wiz'")
        raw_ips = (
            os.getenv("WIZ_BULB_1_IP", "").strip(),
            os.getenv("WIZ_BULB_2_IP", "").strip(),
        )
        bulb_ips = tuple(value for value in raw_ips if value)
        for value in bulb_ips:
            ip_address(value)
        signing_key = os.getenv("WIZ_UDP_SIGNING_KEY", "").strip() or None
        if signing_key and (
            len(signing_key) != 32
            or any(character not in "0123456789abcdefABCDEF" for character in signing_key)
        ):
            raise ValueError("WIZ_UDP_SIGNING_KEY must contain exactly 32 hex characters")
        if backend == "wiz" and not bulb_ips:
            raise ValueError("At least one WIZ_BULB_*_IP is required for the WiZ backend")
        return cls(
            device_backend=backend,
            wake_word=os.getenv("SMART_ROOM_WAKE_WORD", "hey freddie").strip().lower(),
            listen_timeout_seconds=float(
                os.getenv("SMART_ROOM_LISTEN_TIMEOUT_SECONDS", "8")
            ),
            log_level=os.getenv("SMART_ROOM_LOG_LEVEL", "INFO").strip().upper(),
            wiz_bulb_ips=bulb_ips,
            wiz_udp_signing_key=signing_key,
        )
