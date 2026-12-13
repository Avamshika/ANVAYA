"""Tests for ANVAYA's tkinter desktop interface logic."""

import unittest
from unittest.mock import Mock, patch

from assistant import Assistant, AssistantResponse
from app.gui import AnvayaGUI, WINDOW_TITLE, _resolve_assistant, format_result
from tools.windows.executor import ExecutionResult, ExecutionStatus


class GuiTests(unittest.TestCase):
    def test_default_assistant_enables_app_mode_on_native_windows(self) -> None:
        with patch("app.gui.os.name", "nt"):
            assistant = _resolve_assistant(None)

        self.assertFalse(assistant._windows_executor.dry_run)

    def test_default_assistant_stays_in_dry_run_mode_on_posix(self) -> None:
        with patch("app.gui.os.name", "posix"):
            assistant = _resolve_assistant(None)

        self.assertTrue(assistant._windows_executor.dry_run)

    def test_injected_assistant_is_returned_unchanged(self) -> None:
        assistant = Assistant(dry_run=True)

        self.assertIs(_resolve_assistant(assistant), assistant)

    def test_window_title_is_anvaya_companion_title(self) -> None:
        self.assertEqual(WINDOW_TITLE, "ANVAYA – Your Personal AI Companion")

    def test_formats_assistant_response(self) -> None:
        result = AssistantResponse(kind="greeting", message="Hello!")

        self.assertEqual(format_result(result), "Hello!")

    def test_formats_dry_run_result_and_plan(self) -> None:
        result = ExecutionResult(
            status=ExecutionStatus.DRY_RUN,
            message="Dry run only; no application was opened.",
            planned_action="Open Windows Notepad (notepad.exe)",
        )

        self.assertEqual(
            format_result(result),
            "Result: dry_run\n"
            "Planned action: Open Windows Notepad (notepad.exe)\n"
            "Dry run only; no application was opened.",
        )

    def test_send_submits_command_and_displays_pipeline_result(self) -> None:
        gui = AnvayaGUI.__new__(AnvayaGUI)
        gui.command_entry = Mock()
        gui.command_entry.get.return_value = "  open Notepad  "
        gui.assistant = Mock()
        gui.assistant.handle_command.return_value = ExecutionResult(
            status=ExecutionStatus.DRY_RUN,
            message="Dry run only; no application was opened.",
            planned_action="Open Windows Notepad (notepad.exe)",
        )
        gui._append_message = Mock()

        result = gui._handle_send()

        self.assertEqual(result, "break")
        gui.assistant.handle_command.assert_called_once_with("open Notepad")
        gui.command_entry.delete.assert_called_once_with(0, "end")
        self.assertEqual(
            gui._append_message.call_args_list[0].args,
            ("You", "open Notepad"),
        )
        self.assertEqual(
            gui._append_message.call_args_list[1].args,
            (
                "ANVAYA",
                "Result: dry_run\n"
                "Planned action: Open Windows Notepad (notepad.exe)\n"
                "Dry run only; no application was opened.",
            ),
        )

    def test_empty_submission_does_not_call_assistant(self) -> None:
        gui = AnvayaGUI.__new__(AnvayaGUI)
        gui.command_entry = Mock()
        gui.command_entry.get.return_value = "   "
        gui.assistant = Mock()
        gui._append_message = Mock()

        self.assertEqual(gui._handle_send(), "break")
        gui.assistant.handle_command.assert_not_called()
        gui.command_entry.delete.assert_not_called()
        gui._append_message.assert_not_called()


if __name__ == "__main__":
    unittest.main()
