import unittest

from backend.devices import SimulatedLight, VerifiedLightGroup


class VerifiedLightGroupTests(unittest.IsolatedAsyncioTestCase):
    async def test_both_lights_are_changed_and_verified(self) -> None:
        left = SimulatedLight("left")
        right = SimulatedLight("right")
        result = await VerifiedLightGroup([left, right]).set_power(True)

        self.assertTrue(result.success)
        self.assertEqual(result.succeeded, 2)
        self.assertTrue(await left.get_power())
        self.assertTrue(await right.get_power())

    async def test_partial_failure_is_reported_accurately(self) -> None:
        left = SimulatedLight("left")
        right = SimulatedLight("right")
        right.reachable = False
        result = await VerifiedLightGroup([left, right]).set_power(True)

        self.assertFalse(result.success)
        self.assertEqual(result.succeeded, 1)
        self.assertEqual(result.total, 2)
        self.assertIsNotNone(result.devices[1].error)

    def test_duplicate_device_ids_are_rejected(self) -> None:
        with self.assertRaises(ValueError):
            VerifiedLightGroup([SimulatedLight("same"), SimulatedLight("same")])


if __name__ == "__main__":
    unittest.main()

