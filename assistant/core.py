"""Assistant command routing and dry-run orchestration."""

from dataclasses import dataclass

from .router import IntentResult, IntentRouter, IntentType
from tools.windows.executor import ExecutionResult, WindowsActionExecutor


@dataclass(frozen=True)
class AssistantResponse:
    """A conversational response that does not represent a system action."""

    kind: str
    message: str


class Assistant:
    """Represent the assistant while its capabilities are being built."""

    def __init__(self, dry_run: bool = True) -> None:
        self._intent_router = IntentRouter()
        self._windows_executor = WindowsActionExecutor(dry_run=dry_run)

    def status_message(self) -> str:
        """Describe the currently available assistant capability."""
        return "Assistant core is ready; offline intent routing is enabled."

    def route_command(self, command: str) -> IntentResult:
        """Classify a command without executing it."""
        return self._intent_router.route(command)

    def handle_command(self, command: str) -> ExecutionResult | AssistantResponse:
        """Return a greeting response or a Windows dry-run execution result."""
        intent_result = self.route_command(command)
        if intent_result.intent == IntentType.GREETING:
            return AssistantResponse(
                kind="greeting",
                message=intent_result.response or "Hello! How can I help you?",
            )
        return self._windows_executor.execute(intent_result)
