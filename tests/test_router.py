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


if __name__ == "__main__":
    unittest.main()
