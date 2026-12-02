import asyncio
from unittest.mock import patch
import unittest

from backend.config import Settings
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
    async def test_scene_requires_power_and_matching_readback(self):
        from unittest.mock import AsyncMock, Mock

        state = Mock()
        state.get_state.return_value = True
        state.get_scene_id.return_value = 1
        client = AsyncMock()
        client.getSupportedScenes.return_value = ["Sunset", "Custom Mode 1"]
        client.updateState.return_value = [state]
        light = WizLightDevice("left", "192.0.2.1", client=client)
        self.assertEqual(await light.supported_scenes(), {"Sunset"})
        self.assertFalse(await light.activate_scene("Ocean"))
        client.turn_on.assert_not_awaited()
        self.assertFalse(await light.activate_scene("Sunset"))
        self.assertEqual(client.turn_on.await_args.args[0].pilot_params["sceneId"], 3)
        state.get_scene_id.return_value = 3
        self.assertTrue(await light.activate_scene("Sunset"))
        state.get_state.return_value = False
        self.assertFalse(await light.activate_scene("Sunset"))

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


class WizSigningConfigurationTests(unittest.TestCase):
    def test_valid_signing_key_is_loaded(self) -> None:
        with patch.dict(
            "os.environ",
            {"WIZ_UDP_SIGNING_KEY": "0123456789abcdef0123456789abcdef"},
            clear=True,
        ):
            settings = Settings.from_env()
        self.assertEqual(
            settings.wiz_udp_signing_key,
            "0123456789abcdef0123456789abcdef",
        )

    def test_invalid_signing_key_is_rejected(self) -> None:
        with patch.dict("os.environ", {"WIZ_UDP_SIGNING_KEY": "not-a-key"}, clear=True):
            with self.assertRaises(ValueError):
                Settings.from_env()


if __name__ == "__main__":
    unittest.main()
