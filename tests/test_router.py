import unittest

from backend.commands import CommandRouter, Intent


class CommandRouterTests(unittest.TestCase):
    def setUp(self) -> None:
        self.router = CommandRouter()

    def test_supported_variations(self) -> None:
        examples = {
            "turn on the lights": Intent.LIGHTS_ON,
            "Hey Freddie, turn on the lights.": Intent.LIGHTS_ON,
            "Lights on!": Intent.LIGHTS_ON,
            "please switch on both bedroom lights": Intent.LIGHTS_ON,
            "turn off the lights": Intent.LIGHTS_OFF,
            "lights off": Intent.LIGHTS_OFF,
            "switch off my bedroom light please": Intent.LIGHTS_OFF,
        }
        for phrase, expected in examples.items():
            with self.subTest(phrase=phrase):
                self.assertEqual(self.router.route(phrase), expected)

    def test_configured_wake_word_is_supported(self) -> None:
        router = CommandRouter("computer")
        self.assertEqual(router.route("Computer, lights off"), Intent.LIGHTS_OFF)

    def test_brown_preset_does_not_override_explicit_hex(self) -> None:
        brown = self.router.route("turn lights brown")
        self.assertEqual(brown.brightness, 3)
        self.assertGreater(brown.rgb[0], brown.rgb[1])
        self.assertGreater(brown.rgb[1], brown.rgb[2])
        self.assertEqual(self.router.route("set lights to hex a five two a two a").rgb,
                         (165, 42, 42))
        self.assertEqual(self.router.route("set lights to hex zero zero f f zero zero").rgb,
                         (0, 255, 0))
        self.assertIs(self.router.route("set lights to hex f f g"), Intent.UNKNOWN)

    def test_unknown_or_ambiguous_commands_are_rejected(self) -> None:
        for phrase in (
            "play music",
            "lights",
            "turn on and off the lights",
            "make the lights blue or red",
            "run this shell command",
            "",
        ):
            with self.subTest(phrase=phrase):
                self.assertEqual(self.router.route(phrase), Intent.UNKNOWN)

    def test_adjust_hex_by_voice(self):
        cmd = "set lights to hex zero zero eight zero zero zero at "
        color = self.router.route(cmd + "fifty percent saturation and twenty-five percent brightness")
        self.assertEqual((color.rgb, color.brightness), ((128, 255, 128), 25))
        self.assertIs(self.router.route(cmd + "0% saturation and 0% brightness"), Intent.LIGHTS_OFF)
        for suffix in ("101% saturation and 2% brightness", "50% saturation and -1% brightness"):
            self.assertIs(self.router.route(cmd + suffix), Intent.UNKNOWN)


if __name__ == "__main__":
    unittest.main()
