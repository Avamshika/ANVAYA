"""Tests for application configuration."""

import os
import unittest
from unittest.mock import patch

from app.config import AppConfig


class AppConfigTests(unittest.TestCase):
    def test_defaults_are_used_when_environment_is_unset(self) -> None:
        with patch.dict(os.environ, {}, clear=True):
            config = AppConfig.from_environment()

        self.assertEqual(config.app_name, "ANVAYA")
        self.assertEqual(config.environment, "development")

    def test_environment_values_override_defaults(self) -> None:
        values = {
            "ANVAYA_APP_NAME": "Test Anvaya",
            "ANVAYA_ENVIRONMENT": "testing",
        }
        with patch.dict(os.environ, values, clear=True):
            config = AppConfig.from_environment()

        self.assertEqual(config.app_name, "Test Anvaya")
        self.assertEqual(config.environment, "testing")


if __name__ == "__main__":
    unittest.main()
