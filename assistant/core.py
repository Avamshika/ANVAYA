"""Assistant command routing and dry-run orchestration."""

from .router import IntentResult, IntentRouter
from tools.windows.executor import ExecutionResult, WindowsActionExecutor


class Assistant:
    """Represent the assistant while its capabilities are being built."""

    def __init__(self) -> None:
        self._intent_router = IntentRouter()
        self._windows_executor = WindowsActionExecutor()

    def status_message(self) -> str:
        """Describe the currently available assistant capability."""
        return "Assistant core is ready; offline intent routing is enabled."

    def route_command(self, command: str) -> IntentResult:
        """Classify a command without executing it."""
        return self._intent_router.route(command)

    def handle_command(self, command: str) -> ExecutionResult:
        """Route user text and return the Windows dry-run execution result."""
        intent_result = self.route_command(command)
        return self._windows_executor.execute(intent_result)
