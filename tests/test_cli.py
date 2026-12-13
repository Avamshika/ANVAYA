"""Tests for ANVAYA's interactive terminal interface."""

import unittest
from contextlib import redirect_stdout
from io import StringIO
from unittest.mock import Mock, patch

from assistant import AssistantResponse
from app.cli import run_cli
from tools.windows.executor import ExecutionResult, ExecutionStatus


class CliTests(unittest.TestCase):
    def test_reads_repeated_commands_and_displays_results(self) -> None:
        assistant = Mock()
        assistant.handle_command.return_value = ExecutionResult(
            status=ExecutionStatus.DRY_RUN,
            message="Dry run only; no application was opened.",
            planned_action="Open Windows Notepad (notepad.exe)",
        )
        output = StringIO()

        with (
            patch("builtins.input", side_effect=["open Notepad", "unknown", "quit"]),
            redirect_stdout(output),
        ):
            exit_code = run_cli(assistant)

        self.assertEqual(exit_code, 0)
        self.assertEqual(assistant.handle_command.call_count, 2)
        self.assertIn("Result: dry_run", output.getvalue())
        self.assertIn("Planned action: Open Windows Notepad", output.getvalue())
        self.assertIn("Goodbye.", output.getvalue())

    def test_empty_input_is_prompted_and_not_sent_to_assistant(self) -> None:
        assistant = Mock()
        output = StringIO()

        with (
            patch("builtins.input", side_effect=["   ", "exit"]),
            redirect_stdout(output),
        ):
            exit_code = run_cli(assistant)

        self.assertEqual(exit_code, 0)
        assistant.handle_command.assert_not_called()
        self.assertIn("Please enter a command", output.getvalue())

    def test_ctrl_c_exits_cleanly(self) -> None:
        assistant = Mock()
        output = StringIO()

        with (
            patch("builtins.input", side_effect=KeyboardInterrupt),
            redirect_stdout(output),
        ):
            exit_code = run_cli(assistant)

        self.assertEqual(exit_code, 0)
        assistant.handle_command.assert_not_called()
        self.assertIn("Goodbye.", output.getvalue())

    def test_displays_greeting_response(self) -> None:
        assistant = Mock()
        assistant.handle_command.return_value = AssistantResponse(
            kind="greeting", message="Hello! How can I help you?"
        )
        output = StringIO()

        with (
            patch("builtins.input", side_effect=["hello", "quit"]),
            redirect_stdout(output),
        ):
            run_cli(assistant)

        self.assertIn("Response: Hello! How can I help you?", output.getvalue())


if __name__ == "__main__":
    unittest.main()
