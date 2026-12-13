"""Application entry point for ANVAYA."""

from assistant import Assistant

from .config import AppConfig


def run(config: AppConfig | None = None) -> int:
    """Start the minimal application and return its process exit code."""
    active_config = config or AppConfig.from_environment()
    assistant = Assistant()
    print(f"{active_config.app_name} ({active_config.environment})")
    print(assistant.status_message())
    return 0


def main() -> int:
    """Load configuration and start the application."""
    return run()


if __name__ == "__main__":
    raise SystemExit(main())
