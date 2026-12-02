import unittest

from backend.assistant import AssistantCore
from backend.commands import CommandRouter
from backend.devices import SimulatedLight, VerifiedLightGroup
from backend.state import AssistantState


class AssistantCoreTests(unittest.IsolatedAsyncioTestCase):
    def make_assistant(self, *, right_reachable: bool = True) -> AssistantCore:
        left = SimulatedLight("left")
        right = SimulatedLight("right")
        right.reachable = right_reachable
        return AssistantCore(CommandRouter(), VerifiedLightGroup([left, right]))

    async def test_success_response_and_return_to_idle(self) -> None:
        assistant = self.make_assistant()
        self.assertEqual(await assistant.handle_text("lights on"), "Both lights are on.")
        self.assertIs(assistant.states.state, AssistantState.IDLE)

    async def test_unknown_command_does_not_execute(self) -> None:
        assistant = self.make_assistant()
        response = await assistant.handle_text("open the garage")
        self.assertEqual(response, "I didn't understand that command.")
        self.assertIs(assistant.states.state, AssistantState.IDLE)

    async def test_partial_failure_is_not_reported_as_success(self) -> None:
        assistant = self.make_assistant(right_reachable=False)
        response = await assistant.handle_text("turn off the lights")
        self.assertEqual(response, "1 of 2 lights turned off; 1 could not be verified.")
        self.assertIs(assistant.states.state, AssistantState.IDLE)

    async def test_voice_path_uses_explicit_states(self) -> None:
        assistant = self.make_assistant()
        assistant.begin_voice_command()
        self.assertIs(assistant.states.state, AssistantState.LISTENING)
        response = await assistant.handle_voice_text("turn off the lights")
        self.assertEqual(response, "Both lights are off.")
        self.assertIs(assistant.states.state, AssistantState.IDLE)

    async def test_voice_timeout_returns_to_idle_without_action(self) -> None:
        assistant = self.make_assistant()
        assistant.begin_voice_command()
        assistant.cancel_voice_command()
        self.assertIs(assistant.states.state, AssistantState.IDLE)

    async def test_named_color_voice_and_hex(self) -> None:
        assistant = self.make_assistant()
        assistant.begin_voice_command()
        self.assertEqual(await assistant.handle_voice_text("Set the lights to light sky blue."),
                         "Both lights are light sky blue.")
        self.assertEqual(await assistant.handle_text("make the lights #204080"),
                         "Both lights are #204080.")

    async def test_partial_color_failure(self) -> None:
        assistant = self.make_assistant(right_reachable=False)
        self.assertEqual(await assistant.handle_text("make the lights coral"),
                         "I verified coral on 1 of 2 lights.")

    async def test_builtin_presets(self):
        assistant = self.make_assistant()
        listing = await assistant.handle_text("list presets")
        self.assertIn("Sunset", listing)
        self.assertNotIn("Custom Mode", listing)
        assistant.begin_voice_command()
        self.assertEqual(await assistant.handle_voice_text("activate Sunset"),
                         "Sunset verified on 2 of 2 lights.")
        partial = self.make_assistant(right_reachable=False)
        self.assertEqual(await partial.handle_text("use the dim to warm preset"),
                         "Dim-to-warm verified on 1 of 2 lights.")
        self.assertEqual(await assistant.handle_text("activate Sunset and Ocean"),
                         "I didn't understand that command.")

    async def test_describe_hex(self) -> None:
        assistant = self.make_assistant()
        for literal, expected in [
            ("#000000", "0.0%, brightness 0.0%"),
            ("#FFFFFF", "0.0%, brightness 100.0%"),
            ("hex eight zero four zero zero zero", "100.0%, brightness 50.2%"),
            ("#A52A2A", "74.5%, brightness 64.7%"),
        ]:
            assistant.begin_voice_command()
            self.assertEqual(await assistant.handle_voice_text("describe " + literal),
                             "HSV saturation " + expected + ".")
            self.assertIs(assistant.states.state, AssistantState.IDLE)

    async def test_brown_requires_verified_dimming(self) -> None:
        class StuckDimmer(SimulatedLight):
            async def get_color_settings(self):
                return await self.get_color(), 100

        assistant = AssistantCore(CommandRouter(), VerifiedLightGroup([StuckDimmer("left")]))
        self.assertEqual(await assistant.handle_text("turn lights brown"),
                         "I verified brown on 0 of 1 lights.")


if __name__ == "__main__":
    unittest.main()
