"""Integration tests for assistant routing and Windows dry-run planning."""

import subprocess
import unittest
from unittest.mock import patch

from assistant import Assistant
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

    def test_explicit_live_mode_cannot_launch_notepad(self) -> None:
        assistant = Assistant(dry_run=False)
        with patch.object(subprocess, "Popen") as popen_mock:
            result = assistant.handle_command("open Notepad")

        self.assertEqual(result.status, ExecutionStatus.DRY_RUN)
        self.assertEqual(result.planned_action, "Open Windows Notepad (notepad.exe)")
        popen_mock.assert_not_called()


if __name__ == "__main__":
    unittest.main()
