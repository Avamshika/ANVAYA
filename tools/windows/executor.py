"""Dry-run-only dispatcher for the initial Windows assistant intents."""

from dataclasses import dataclass
from enum import Enum
import os
import subprocess

from assistant.router import IntentResult, IntentType

from .application_allowlist import APPLICATION_ALLOWLIST, ApplicationTarget


class ExecutionStatus(str, Enum):
    """Possible outcomes from the dry-run execution layer."""

    DRY_RUN = "dry_run"
    DENIED = "denied"
    UNSUPPORTED = "unsupported"
    STARTED = "started"
    FAILED = "failed"


@dataclass(frozen=True)
class ExecutionResult:
    """Structured outcome; planned_action is present for dry-run plans."""

    status: ExecutionStatus
    message: str
    planned_action: str | None = None


class WindowsActionExecutor:
    """Plan actions, with opt-in launching for fixed apps on native Windows."""

    def __init__(self, dry_run: bool = True) -> None:
        """Create an executor; dry-run mode is enabled by default."""
        self.dry_run = dry_run

    _STATIC_ACTIONS = {
        IntentType.INCREASE_VOLUME: "Increase system volume by one step",
        IntentType.DECREASE_VOLUME: "Decrease system volume by one step",
        IntentType.LOCK_PC: "Request that Windows lock the workstation",
        IntentType.TELL_TIME: "Read the current local time",
    }

    def execute(self, intent_result: IntentResult) -> ExecutionResult:
        """Return a plan or launch only a fixed allowlisted app when enabled."""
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

    def _plan_application(self, intent_result: IntentResult) -> ExecutionResult:
        """Resolve only an exact allowlisted application name."""
        application = intent_result.parameters.get("application")
        if not isinstance(application, str):
            return ExecutionResult(
                status=ExecutionStatus.DENIED,
                message="Application request denied; name is missing or invalid.",
            )

        target = APPLICATION_ALLOWLIST.get(application.strip().casefold())
        if target is None:
            return ExecutionResult(
                status=ExecutionStatus.DENIED,
                message="Application request denied; application is not allowlisted.",
            )

        if (
            self.dry_run
            or os.name != "nt"
            or target.executable_path is None
        ):
            return self._dry_run_application(target)

        try:
            subprocess.Popen([target.executable_path], shell=False)
        except OSError:
            return ExecutionResult(
                status=ExecutionStatus.FAILED,
                message="Could not start the allowlisted application.",
                planned_action=target.display_name,
            )

        return ExecutionResult(
            status=ExecutionStatus.STARTED,
            message="The allowlisted application launch was started.",
            planned_action=target.display_name,
        )

    @staticmethod
    def _dry_run_application(target: ApplicationTarget) -> ExecutionResult:
        """Describe an application request without launching it."""
        return ExecutionResult(
            status=ExecutionStatus.DRY_RUN,
            message="Dry run only; no application was opened.",
            planned_action=target.display_name,
        )
