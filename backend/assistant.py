"""Text-level orchestration used by tests and the Milestone 1 demo."""

from __future__ import annotations

from backend.commands import CommandRouter, Intent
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
            intent = self.router.route(text)
            if intent is Intent.UNKNOWN:
                self.states.transition(AssistantState.RESPONDING)
                response = "I didn't understand that command."
            else:
                self.states.transition(AssistantState.EXECUTING)
                result = await self.lights.set_power(intent is Intent.LIGHTS_ON)
                self.states.transition(AssistantState.RESPONDING)
                response = for_group_result(result)
            self.states.transition(AssistantState.IDLE)
            return response
        except Exception:
            self.states.fail()
            self.states.transition(AssistantState.IDLE)
            return "The request failed safely."

