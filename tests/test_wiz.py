import asyncio
import unittest

from backend.devices import DeviceError
from backend.devices.wiz import WizLightDevice


class FakeState:
    def __init__(self, on: bool | None) -> None:
        self.on = on

    def get_state(self) -> bool | None:
        return self.on


class FakeWizClient:
    def __init__(self) -> None:
        self.on = False
        self.failures = 0

    async def turn_on(self) -> None:
        if self.failures:
            self.failures -= 1
            raise TimeoutError("temporary failure")
        self.on = True

    async def turn_off(self) -> None:
        self.on = False

    async def updateState(self):
        return [FakeState(self.on)]


class WizLightDeviceTests(unittest.IsolatedAsyncioTestCase):
    async def test_power_request_and_state_query(self) -> None:
        client = FakeWizClient()
        light = WizLightDevice("left", "192.0.2.1", client=client)
        await light.set_power(True)
        self.assertTrue(await light.get_power())

    async def test_retry_is_bounded_and_can_recover(self) -> None:
        client = FakeWizClient()
        client.failures = 1
        light = WizLightDevice("left", "192.0.2.1", retries=2, client=client)
        await light.set_power(True)
        self.assertTrue(client.on)

    async def test_timeout_becomes_device_error(self) -> None:
        class SlowClient(FakeWizClient):
            async def turn_on(self) -> None:
                await asyncio.sleep(0.1)

        light = WizLightDevice(
            "left", "192.0.2.1", timeout_seconds=0.001, retries=1, client=SlowClient()
        )
        with self.assertRaises(DeviceError):
            await light.set_power(True)


if __name__ == "__main__":
    unittest.main()
