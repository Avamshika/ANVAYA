"""Centralized configuration for the ANVAYA application."""

from dataclasses import dataclass
import os


@dataclass(frozen=True)
class AppConfig:
    """Settings needed to start the application.

    Values can be overridden with ``ANVAYA_APP_NAME`` and
    ``ANVAYA_ENVIRONMENT`` environment variables.
    """

    app_name: str = "ANVAYA"
    environment: str = "development"

    @classmethod
    def from_environment(cls) -> "AppConfig":
        """Create configuration from the environment and safe defaults."""
        return cls(
            app_name=os.environ.get("ANVAYA_APP_NAME", "ANVAYA"),
            environment=os.environ.get("ANVAYA_ENVIRONMENT", "development"),
        )
