"""Minimal interactive terminal interface for ANVAYA."""

from assistant import Assistant, AssistantResponse


def run_cli(assistant: Assistant | None = None) -> int:
    """Read commands and display their dry-run results until the user exits."""
    active_assistant = assistant or Assistant()
    print("ANVAYA terminal (dry-run). Type 'exit' or 'quit' to leave.")

    try:
        while True:
            command = input("You> ")
            cleaned_command = command.strip()

            if cleaned_command.casefold() in {"exit", "quit"}:
                print("Goodbye.")
                return 0
            if not cleaned_command:
                print("Please enter a command, or type 'exit' to leave.")
                continue

            result = active_assistant.handle_command(cleaned_command)
            if isinstance(result, AssistantResponse):
                print(f"Response: {result.message}")
                continue
            print(f"Result: {result.status.value}")
            if result.planned_action:
                print(f"Planned action: {result.planned_action}")
            print(result.message)
    except (KeyboardInterrupt, EOFError):
        print("\nGoodbye.")
        return 0


def main() -> int:
    """Run the interactive terminal interface."""
    return run_cli()


if __name__ == "__main__":
    raise SystemExit(main())
