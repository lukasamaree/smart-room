"""Explicit assistant operating states and legal transitions."""

from __future__ import annotations

from enum import Enum


class AssistantState(str, Enum):
    IDLE = "IDLE"
    WAKE_WORD_DETECTED = "WAKE_WORD_DETECTED"
    LISTENING = "LISTENING"
    TRANSCRIBING = "TRANSCRIBING"
    PROCESSING = "PROCESSING"
    EXECUTING = "EXECUTING"
    RESPONDING = "RESPONDING"
    ERROR = "ERROR"


class StateMachine:
    _ALLOWED = {
        AssistantState.IDLE: {
            AssistantState.WAKE_WORD_DETECTED,
            AssistantState.PROCESSING,  # text-only development entry point
        },
        AssistantState.WAKE_WORD_DETECTED: {AssistantState.LISTENING},
        AssistantState.LISTENING: {AssistantState.TRANSCRIBING, AssistantState.IDLE},
        AssistantState.TRANSCRIBING: {AssistantState.PROCESSING},
        AssistantState.PROCESSING: {
            AssistantState.EXECUTING,
            AssistantState.RESPONDING,
        },
        AssistantState.EXECUTING: {AssistantState.RESPONDING},
        AssistantState.RESPONDING: {AssistantState.IDLE},
        AssistantState.ERROR: {AssistantState.IDLE},
    }

    def __init__(self) -> None:
        self.state = AssistantState.IDLE

    def transition(self, state: AssistantState) -> None:
        if state not in self._ALLOWED[self.state]:
            raise ValueError(f"Illegal transition: {self.state.value} -> {state.value}")
        self.state = state

    def fail(self) -> None:
        self.state = AssistantState.ERROR

