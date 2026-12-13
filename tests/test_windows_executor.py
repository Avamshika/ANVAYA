"""Tests for the dry-run-only Windows action dispatcher."""

import subprocess
import unittest
from unittest.mock import patch
from pathlib import PureWindowsPath

from assistant.router import IntentResult, IntentType
from tools.windows.application_allowlist import (
    APPLICATION_ALLOWLIST,
    NOTEPAD_EXECUTABLE_PATH,
)
from tools.windows.executor import (
    ExecutionResult,
    ExecutionStatus,
    WindowsActionExecutor,
)


class WindowsActionExecutorTests(unittest.TestCase):
    def setUp(self) -> None:
        self.executor = WindowsActionExecutor()

    def test_allowlist_contains_only_notepad_and_calculator(self) -> None:
        self.assertEqual(set(APPLICATION_ALLOWLIST), {"notepad", "calculator"})
        self.assertTrue(PureWindowsPath(NOTEPAD_EXECUTABLE_PATH).is_absolute())
        self.assertEqual(
            APPLICATION_ALLOWLIST["notepad"].executable_path,
            NOTEPAD_EXECUTABLE_PATH,
        )
        self.assertIsNone(APPLICATION_ALLOWLIST["calculator"].executable_path)

    def test_allowlisted_applications_return_dry_run_plans(self) -> None:
        cases = (
            ("Notepad", "Open Windows Notepad (notepad.exe)"),
            (" calculator ", "Open Windows Calculator (calc.exe)"),
        )
        for application, expected_plan in cases:
            with self.subTest(application=application):
                result = self.executor.execute(
                    IntentResult(
                        intent=IntentType.OPEN_APPLICATION,
                        parameters={"application": application},
                    )
                )
                self.assertEqual(result.status, ExecutionStatus.DRY_RUN)
                self.assertEqual(result.planned_action, expected_plan)

    def test_unapproved_names_and_paths_are_denied(self) -> None:
        unapproved_values = (
            "PowerShell",
            "notepad.exe",
            r"C:\Windows\System32\notepad.exe",
            "../../notepad",
        )
        for application in unapproved_values:
            with self.subTest(application=application):
                result = self.executor.execute(
                    IntentResult(
                        intent=IntentType.OPEN_APPLICATION,
                        parameters={"application": application},
                    )
                )
                self.assertEqual(result.status, ExecutionStatus.DENIED)
                self.assertIsNone(result.planned_action)

    def test_all_known_non_application_intents_return_plans(self) -> None:
        cases = (
            (IntentType.INCREASE_VOLUME, "Increase system volume by one step"),
            (IntentType.DECREASE_VOLUME, "Decrease system volume by one step"),
            (IntentType.LOCK_PC, "Request that Windows lock the workstation"),
            (IntentType.TELL_TIME, "Read the current local time"),
        )
        for intent, expected_plan in cases:
            with self.subTest(intent=intent):
                result = self.executor.execute(IntentResult(intent=intent))
                self.assertEqual(result.status, ExecutionStatus.DRY_RUN)
                self.assertEqual(result.planned_action, expected_plan)

    def test_unknown_intent_is_unsupported(self) -> None:
        result = self.executor.execute(IntentResult(intent=IntentType.UNKNOWN))

        self.assertEqual(result.status, ExecutionStatus.UNSUPPORTED)
        self.assertIsNone(result.planned_action)

    def test_no_subprocess_action_is_performed(self) -> None:
        intent_results = (
            IntentResult(
                intent=IntentType.OPEN_APPLICATION,
                parameters={"application": "notepad"},
            ),
            IntentResult(intent=IntentType.LOCK_PC),
            IntentResult(intent=IntentType.INCREASE_VOLUME),
        )

        with patch.object(subprocess, "Popen") as popen_mock:
            results = [self.executor.execute(item) for item in intent_results]

        self.assertTrue(all(r.status == ExecutionStatus.DRY_RUN for r in results))
        popen_mock.assert_not_called()

    def test_default_mode_is_dry_run(self) -> None:
        with patch.object(subprocess, "Popen") as popen_mock:
            result = self.executor.execute(
                IntentResult(
                    intent=IntentType.OPEN_APPLICATION,
                    parameters={"application": "notepad"},
                )
            )

        self.assertEqual(result.status, ExecutionStatus.DRY_RUN)
        popen_mock.assert_not_called()

    def test_live_mode_launches_fixed_notepad_path_on_native_windows(self) -> None:
        executor = WindowsActionExecutor(dry_run=False)
        with patch.object(subprocess, "Popen") as popen_mock:
            with patch("tools.windows.executor.os.name", "nt"):
                result = executor.execute(
                    IntentResult(
                        intent=IntentType.OPEN_APPLICATION,
                        parameters={"application": "notepad"},
                    )
                )

        self.assertEqual(result.status, ExecutionStatus.STARTED)
        self.assertEqual(result.planned_action, "Open Windows Notepad (notepad.exe)")
        popen_mock.assert_called_once_with([NOTEPAD_EXECUTABLE_PATH], shell=False)

    def test_live_mode_stays_dry_run_on_posix_and_wsl(self) -> None:
        executor = WindowsActionExecutor(dry_run=False)
        with (
            patch("tools.windows.executor.os.name", "posix"),
            patch.object(subprocess, "Popen") as popen_mock,
        ):
            result = executor.execute(
                IntentResult(
                    intent=IntentType.OPEN_APPLICATION,
                    parameters={"application": "notepad"},
                )
            )

        self.assertEqual(result.status, ExecutionStatus.DRY_RUN)
        popen_mock.assert_not_called()

    def test_calculator_remains_dry_run_even_in_live_mode(self) -> None:
        executor = WindowsActionExecutor(dry_run=False)
        with (
            patch("tools.windows.executor.os.name", "nt"),
            patch.object(subprocess, "Popen") as popen_mock,
        ):
            result = executor.execute(
                IntentResult(
                    intent=IntentType.OPEN_APPLICATION,
                    parameters={"application": "calculator"},
                )
            )

        self.assertEqual(result.status, ExecutionStatus.DRY_RUN)
        popen_mock.assert_not_called()

    def test_sensitive_and_other_intents_remain_dry_run_on_native_windows(self) -> None:
        executor = WindowsActionExecutor(dry_run=False)
        intents = (
            IntentType.LOCK_PC,
            IntentType.INCREASE_VOLUME,
            IntentType.DECREASE_VOLUME,
            IntentType.TELL_TIME,
        )
        with (
            patch("tools.windows.executor.os.name", "nt"),
            patch.object(subprocess, "Popen") as popen_mock,
        ):
            results = [
                executor.execute(IntentResult(intent=intent)) for intent in intents
            ]

        self.assertTrue(
            all(result.status == ExecutionStatus.DRY_RUN for result in results)
        )
        popen_mock.assert_not_called()

    def test_live_mode_denies_unknown_applications_on_native_windows(self) -> None:
        executor = WindowsActionExecutor(dry_run=False)
        with (
            patch("tools.windows.executor.os.name", "nt"),
            patch.object(subprocess, "Popen") as popen_mock,
        ):
            result = executor.execute(
                IntentResult(
                    intent=IntentType.OPEN_APPLICATION,
                    parameters={"application": r"C:\Windows\System32\notepad.exe"},
                )
            )

        self.assertEqual(result.status, ExecutionStatus.DENIED)
        popen_mock.assert_not_called()

    def test_notepad_launch_os_error_returns_safe_failure(self) -> None:
        executor = WindowsActionExecutor(dry_run=False)
        with (
            patch("tools.windows.executor.os.name", "nt"),
            patch.object(subprocess, "Popen", side_effect=OSError("system details")),
        ):
            result = executor.execute(
                IntentResult(
                    intent=IntentType.OPEN_APPLICATION,
                    parameters={"application": "notepad"},
                )
            )

        self.assertEqual(result.status, ExecutionStatus.FAILED)
        self.assertEqual(result.message, "Could not start the allowlisted application.")
        self.assertNotIn("system details", result.message)

    def test_result_is_structured(self) -> None:
        result = self.executor.execute(IntentResult(intent=IntentType.TELL_TIME))

        self.assertIsInstance(result, ExecutionResult)
        self.assertIsInstance(result.status, ExecutionStatus)
        self.assertIsInstance(result.message, str)
        self.assertIsInstance(result.planned_action, str)

    def test_rejects_non_intent_result(self) -> None:
        with self.assertRaisesRegex(TypeError, "IntentResult"):
            self.executor.execute("lock pc")  # type: ignore[arg-type]


if __name__ == "__main__":
    unittest.main()
