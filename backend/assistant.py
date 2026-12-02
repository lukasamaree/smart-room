"""Text-level orchestration used by tests and the Milestone 1 demo."""

from __future__ import annotations

from backend.commands import CommandRouter, Intent
from backend.commands.router import DescribeHex, SetColor
from backend.commands.scenes import ActivateScene
from backend.devices.simulated import VerifiedLightGroup
from backend.responses import for_group_result
from backend.state import AssistantState, StateMachine


class AssistantCore:
    def __init__(self, router: CommandRouter, lights: VerifiedLightGroup) -> None:
        self.router = router
        self.lights = lights
        self.states = StateMachine()

    async def handle_text(self, text: str) -> str:
        if self.states.state is not AssistantState.IDLE:
            return "The assistant is busy."

        try:
            self.states.transition(AssistantState.PROCESSING)
            return await self._handle_processing(text)
        except Exception:
            return self._fail_safely()

    def begin_voice_command(self) -> None:
        """Advance through wake/listen states before microphone capture."""
        self.states.transition(AssistantState.WAKE_WORD_DETECTED)
        self.states.transition(AssistantState.LISTENING)

    async def handle_voice_text(self, text: str) -> str:
        """Handle locally transcribed text from an active voice command."""
        try:
            self.states.transition(AssistantState.TRANSCRIBING)
            self.states.transition(AssistantState.PROCESSING)
            return await self._handle_processing(text)
        except Exception:
            return self._fail_safely()

    def cancel_voice_command(self) -> None:
        if self.states.state is AssistantState.LISTENING:
            self.states.transition(AssistantState.IDLE)

    async def _handle_processing(self, text: str) -> str:
        intent = self.router.route(text)
        if intent is Intent.UNKNOWN:
            self.states.transition(AssistantState.RESPONDING)
            response = "I didn't understand that command."
        elif intent is Intent.LIST_SCENES:
            names = await self.lights.common_scenes()
            self.states.transition(AssistantState.RESPONDING)
            response = "Available presets: " + ", ".join(names) + "." if names else "No shared presets."
        elif isinstance(intent, ActivateScene):
            self.states.transition(AssistantState.EXECUTING)
            verified, total = await self.lights.activate_scene(intent.name)
            self.states.transition(AssistantState.RESPONDING)
            response = f"{intent.name} verified on {verified} of {total} lights."
        elif isinstance(intent, DescribeHex):
            self.states.transition(AssistantState.RESPONDING)
            response = intent.describe()
        elif isinstance(intent, SetColor):
            self.states.transition(AssistantState.EXECUTING)
            verified, total = await self.lights.set_color(intent.rgb, intent.brightness)
            self.states.transition(AssistantState.RESPONDING)
            if verified == total == 2:
                response = f"Both lights are {intent.name}."
            else:
                response = f"I verified {intent.name} on {verified} of {total} lights."
        else:
            self.states.transition(AssistantState.EXECUTING)
            result = await self.lights.set_power(intent is Intent.LIGHTS_ON)
            self.states.transition(AssistantState.RESPONDING)
            response = for_group_result(result)
        self.states.transition(AssistantState.IDLE)
        return response

    def _fail_safely(self) -> str:
        self.states.fail()
        self.states.transition(AssistantState.IDLE)
        return "The request failed safely."
