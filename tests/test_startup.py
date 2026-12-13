"""Tests for application startup behavior."""

import unittest
from contextlib import redirect_stdout
from io import StringIO

from app.config import AppConfig
from app.main import run


class StartupTests(unittest.TestCase):
    def test_run_reports_app_and_assistant_status(self) -> None:
        output = StringIO()

        with redirect_stdout(output):
            exit_code = run(AppConfig(app_name="ANVAYA Test", environment="test"))

        self.assertEqual(exit_code, 0)
        self.assertIn("ANVAYA Test (test)", output.getvalue())
        self.assertIn("Assistant core is ready", output.getvalue())


if __name__ == "__main__":
    unittest.main()
