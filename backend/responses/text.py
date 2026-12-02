"""Accurate, short responses based on verified results."""

from backend.devices.base import GroupResult


def for_group_result(result: GroupResult) -> str:
    state = "on" if result.requested_on else "off"
    if result.success:
        if result.total == 1:
            return f"The light is {state}."
        return f"Both lights are {state}." if result.total == 2 else f"All lights are {state}."
    if result.succeeded:
        return (
            f"{result.succeeded} of {result.total} lights turned {state}; "
            f"{result.total - result.succeeded} could not be verified."
        )
    return f"I couldn't verify that any lights turned {state}."

