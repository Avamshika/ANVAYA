"""Integration tests for assistant routing and Windows dry-run planning."""

import subprocess
import unittest
from unittest.mock import patch

from assistant import Assistant
from tools.windows.application_allowlist import NOTEPAD_EXECUTABLE_PATH
from tools.windows.executor import ExecutionStatus


class AssistantIntegrationTests(unittest.TestCase):
    def setUp(self) -> None:
        self.assistant = Assistant()

    def test_user_commands_route_to_dry_run_plans(self) -> None:
        cases = (
            ("open Notepad", "Open Windows Notepad (notepad.exe)"),
            ("open Calculator", "Open Windows Calculator (calc.exe)"),
            ("increase volume", "Increase system volume by one step"),
            ("volume down", "Decrease system volume by one step"),
            ("lock pc", "Request that Windows lock the workstation"),
            ("what time is it", "Read the current local time"),
        )

        with (
            patch.object(subprocess, "run") as run_mock,
            patch.object(subprocess, "Popen") as popen_mock,
        ):
            for command, expected_plan in cases:
                with self.subTest(command=command):
                    result = self.assistant.handle_command(command)
                    self.assertEqual(result.status, ExecutionStatus.DRY_RUN)
                    self.assertEqual(result.planned_action, expected_plan)

        run_mock.assert_not_called()
        popen_mock.assert_not_called()

    def test_unknown_command_returns_unsupported_without_action(self) -> None:
        with (
            patch.object(subprocess, "run") as run_mock,
            patch.object(subprocess, "Popen") as popen_mock,
        ):
            result = self.assistant.handle_command("delete all files")

        self.assertEqual(result.status, ExecutionStatus.UNSUPPORTED)
        self.assertIsNone(result.planned_action)
        run_mock.assert_not_called()
        popen_mock.assert_not_called()

    def test_explicit_live_mode_launches_notepad_only_on_native_windows(self) -> None:
        assistant = Assistant(dry_run=False)
        with (
            patch("tools.windows.executor.os.name", "nt"),
            patch.object(subprocess, "Popen") as popen_mock,
        ):
            result = assistant.handle_command("open Notepad")

        self.assertEqual(result.status, ExecutionStatus.STARTED)
        self.assertEqual(result.planned_action, "Open Windows Notepad (notepad.exe)")
        popen_mock.assert_called_once_with(
            [r"C:\Windows\System32\notepad.exe"], shell=False
        )

    def test_explicit_live_mode_stays_dry_run_on_posix(self) -> None:
        assistant = Assistant(dry_run=False)
        with (
            patch("tools.windows.executor.os.name", "posix"),
            patch.object(subprocess, "Popen") as popen_mock,
        ):
            result = assistant.handle_command("open Notepad")

        self.assertEqual(result.status, ExecutionStatus.DRY_RUN)
        popen_mock.assert_not_called()

    def test_explicit_live_mode_does_not_execute_sensitive_actions(self) -> None:
        assistant = Assistant(dry_run=False)
        with (
            patch("tools.windows.executor.os.name", "nt"),
            patch.object(subprocess, "Popen") as popen_mock,
        ):
            result = assistant.handle_command("lock pc")

        self.assertEqual(result.status, ExecutionStatus.DRY_RUN)
        self.assertEqual(
            result.planned_action,
            "Request that Windows lock the workstation",
        )
        popen_mock.assert_not_called()

    def test_telugu_english_application_phrases_use_allowlisted_targets(self) -> None:
        assistant = Assistant(dry_run=False)
        cases = (
            ("Notepad open chey", ExecutionStatus.STARTED),
            ("Notepad teruvu", ExecutionStatus.STARTED),
            ("Notepad kholo", ExecutionStatus.STARTED),
            ("Calculator open chey", ExecutionStatus.DRY_RUN),
            ("Calculator teruvu", ExecutionStatus.DRY_RUN),
        )
        with (
            patch("tools.windows.executor.os.name", "nt"),
            patch.object(subprocess, "Popen") as popen_mock,
        ):
            for command, expected_status in cases:
                with self.subTest(command=command):
                    result = assistant.handle_command(command)
                    self.assertEqual(result.status, expected_status)

        self.assertEqual(popen_mock.call_count, 3)
        self.assertTrue(
            all(
                call.args == ([NOTEPAD_EXECUTABLE_PATH],)
                and call.kwargs == {"shell": False}
                for call in popen_mock.call_args_list
            )
        )


if __name__ == "__main__":
    unittest.main()
