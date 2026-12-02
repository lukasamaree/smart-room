"""Device interfaces and safe implementations."""

from .base import DeviceError, DeviceResult, GroupResult, LightDevice
from .simulated import SimulatedLight, VerifiedLightGroup

__all__ = [
    "DeviceResult",
    "DeviceError",
    "GroupResult",
    "LightDevice",
    "SimulatedLight",
    "VerifiedLightGroup",
]

