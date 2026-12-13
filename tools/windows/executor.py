"""Dry-run-only dispatcher for the initial Windows assistant intents."""

from dataclasses import dataclass
from enum import Enum

from assistant.router import IntentResult, IntentType

from .application_allowlist import APPLICATION_ALLOWLIST


class ExecutionStatus(str, Enum):
    """Possible outcomes from the dry-run execution layer."""

    DRY_RUN = "dry_run"
    DENIED = "denied"
    UNSUPPORTED = "unsupported"


@dataclass(frozen=True)
class ExecutionResult:
    """Structured outcome; planned_action is present for dry-run plans."""

    status: ExecutionStatus
    message: str
    planned_action: str | None = None


class WindowsActionExecutor:
    """Describe approved actions without invoking Windows or a process."""

    _STATIC_ACTIONS = {
        IntentType.INCREASE_VOLUME: "Increase system volume by one step",
        IntentType.DECREASE_VOLUME: "Decrease system volume by one step",
        IntentType.LOCK_PC: "Request that Windows lock the workstation",
        IntentType.TELL_TIME: "Read the current local time",
    }

    def execute(self, intent_result: IntentResult) -> ExecutionResult:
        """Return a dry-run plan, denial, or unsupported result."""
        if not isinstance(intent_result, IntentResult):
            raise TypeError("intent_result must be an IntentResult instance")

        if intent_result.intent == IntentType.OPEN_APPLICATION:
            return self._plan_application(intent_result)

        action = self._STATIC_ACTIONS.get(intent_result.intent)
        if action is None:
            return ExecutionResult(
                status=ExecutionStatus.UNSUPPORTED,
                message="This intent is not supported by the Windows executor.",
            )

        return ExecutionResult(
            status=ExecutionStatus.DRY_RUN,
            message="Dry run only; no system action was performed.",
            planned_action=action,
        )

    @staticmethod
    def _plan_application(intent_result: IntentResult) -> ExecutionResult:
        """Resolve only an exact allowlisted application name."""
        application = intent_result.parameters.get("application")
        if not isinstance(application, str):
            return ExecutionResult(
                status=ExecutionStatus.DENIED,
                message="Application request denied; name is missing or invalid.",
            )

        action = APPLICATION_ALLOWLIST.get(application.strip().casefold())
        if action is None:
            return ExecutionResult(
                status=ExecutionStatus.DENIED,
                message="Application request denied; application is not allowlisted.",
            )

        return ExecutionResult(
            status=ExecutionStatus.DRY_RUN,
            message="Dry run only; no application was opened.",
            planned_action=action,
        )
