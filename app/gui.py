"""Lightweight tkinter desktop interface for ANVAYA."""

import os
import tkinter as tk
from tkinter import ttk

from assistant import Assistant, AssistantResponse
from tools.windows.executor import ExecutionResult


WINDOW_TITLE = "ANVAYA – Your Personal AI Companion"
BACKGROUND = "#111827"
PANEL = "#1f2937"
FOREGROUND = "#f9fafb"
MUTED = "#9ca3af"
ACCENT = "#38bdf8"


def _resolve_assistant(assistant: Assistant | None) -> Assistant:
    """Use the injected assistant or select safe GUI mode for this platform."""
    if assistant is not None:
        return assistant
    return Assistant(dry_run=os.name != "nt")


def format_result(result: AssistantResponse | ExecutionResult) -> str:
    """Format the assistant pipeline result for the conversation view."""
    if isinstance(result, AssistantResponse):
        return result.message

    lines = [f"Result: {result.status.value}"]
    if result.planned_action:
        lines.append(f"Planned action: {result.planned_action}")
    lines.append(result.message)
    return "\n".join(lines)


class AnvayaGUI:
    """Build a dark desktop interface around the existing Assistant."""

    def __init__(self, root: tk.Tk, assistant: Assistant | None = None) -> None:
        self.root = root
        self.assistant = _resolve_assistant(assistant)
        self.root.title(WINDOW_TITLE)
        self.root.configure(bg=BACKGROUND)
        self.root.geometry("760x600")
        self.root.minsize(560, 420)

        style = ttk.Style(self.root)
        style.configure(
            "Anvaya.Vertical.TScrollbar",
            background=PANEL,
            troughcolor=BACKGROUND,
            arrowcolor=FOREGROUND,
        )

        header = tk.Frame(root, bg=BACKGROUND, padx=28, pady=22)
        header.pack(fill="x")
        tk.Label(
            header,
            text="ANVAYA",
            bg=BACKGROUND,
            fg=FOREGROUND,
            font=("TkDefaultFont", 22, "bold"),
        ).pack(anchor="w")
        tk.Label(
            header,
            text=self.assistant.status_message(),
            bg=BACKGROUND,
            fg=MUTED,
            font=("TkDefaultFont", 10),
        ).pack(anchor="w", pady=(5, 0))

        conversation_frame = tk.Frame(root, bg=PANEL, padx=14, pady=14)
        conversation_frame.pack(fill="both", expand=True, padx=28, pady=(0, 18))
        self.conversation = tk.Text(
            conversation_frame,
            bg=PANEL,
            fg=FOREGROUND,
            insertbackground=FOREGROUND,
            relief="flat",
            wrap="word",
            padx=10,
            pady=10,
            font=("TkDefaultFont", 11),
            state="disabled",
        )
        scrollbar = ttk.Scrollbar(
            conversation_frame,
            orient="vertical",
            command=self.conversation.yview,
            style="Anvaya.Vertical.TScrollbar",
        )
        self.conversation.configure(yscrollcommand=scrollbar.set)
        self.conversation.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        composer = tk.Frame(root, bg=BACKGROUND)
        composer.pack(fill="x", padx=28, pady=(0, 24))
        self.command_entry = tk.Entry(
            composer,
            bg=PANEL,
            fg=FOREGROUND,
            insertbackground=FOREGROUND,
            relief="flat",
            font=("TkDefaultFont", 11),
        )
        self.command_entry.pack(side="left", fill="x", expand=True, ipady=12, padx=(0, 10))
        self.command_entry.bind("<Return>", self._handle_send)
        tk.Button(
            composer,
            text="Send",
            command=self._handle_send,
            bg=ACCENT,
            fg="#082f49",
            activebackground="#7dd3fc",
            activeforeground="#082f49",
            relief="flat",
            padx=20,
            pady=9,
            font=("TkDefaultFont", 10, "bold"),
            cursor="hand2",
        ).pack(side="right")
        self.command_entry.focus_set()

    def _append_message(self, speaker: str, message: str) -> None:
        self.conversation.configure(state="normal")
        self.conversation.insert(tk.END, f"{speaker}\n{message}\n\n")
        self.conversation.configure(state="disabled")
        self.conversation.see(tk.END)

    def _handle_send(self, _event: object = None) -> str:
        command = self.command_entry.get().strip()
        if not command:
            return "break"

        self.command_entry.delete(0, tk.END)
        self._append_message("You", command)
        result = self.assistant.handle_command(command)
        self._append_message("ANVAYA", format_result(result))
        return "break"


def main() -> None:
    """Launch ANVAYA's desktop window."""
    root = tk.Tk()
    AnvayaGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
