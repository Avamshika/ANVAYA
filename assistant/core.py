"""Minimal assistant core with no external or device integrations."""

from .router import IntentResult, IntentRouter


class Assistant:
    """Represent the assistant while its capabilities are being built."""

    def __init__(self) -> None:
        self._intent_router = IntentRouter()

    def status_message(self) -> str:
        """Describe the currently available assistant capability."""
        return "Assistant core is ready; offline intent routing is enabled."

    def route_command(self, command: str) -> IntentResult:
        """Classify a command without executing it."""
        return self._intent_router.route(command)
