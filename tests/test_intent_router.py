"""Tests for offline assistant intent routing."""

import unittest

from assistant import Assistant, IntentResult, IntentRouter, IntentType


class IntentRouterTests(unittest.TestCase):
    def setUp(self) -> None:
        self.router = IntentRouter()

    def test_routes_english_commands(self) -> None:
        examples = (
            ("increase volume", IntentType.INCREASE_VOLUME),
            ("volume down", IntentType.DECREASE_VOLUME),
            ("lock my PC", IntentType.LOCK_PC),
            ("What time is it?", IntentType.TELL_TIME),
        )
        for command, expected_intent in examples:
            with self.subTest(command=command):
                result = self.router.route(command)
                self.assertEqual(result.intent, expected_intent)
                self.assertEqual(result.parameters, {})

    def test_routes_telugu_english_commands(self) -> None:
        examples = (
            ("volume penchu", IntentType.INCREASE_VOLUME),
            ("volume tagginchu", IntentType.DECREASE_VOLUME),
            ("pc lock cheyyi", IntentType.LOCK_PC),
            ("time cheppu", IntentType.TELL_TIME),
        )
        for command, expected_intent in examples:
            with self.subTest(command=command):
                self.assertEqual(self.router.route(command).intent, expected_intent)

    def test_open_application_includes_application_parameter(self) -> None:
        result = self.router.route("Please open Calculator!")

        self.assertEqual(result, IntentResult(
            intent=IntentType.OPEN_APPLICATION,
            parameters={"application": "Calculator"},
        ))

    def test_unknown_command_returns_safe_unknown_intent(self) -> None:
        result = self.router.route("delete all my files")

        self.assertEqual(result.intent, IntentType.UNKNOWN)
        self.assertEqual(result.parameters, {})

    def test_empty_command_is_unknown(self) -> None:
        self.assertEqual(self.router.route("  ").intent, IntentType.UNKNOWN)

    def test_assistant_exposes_router_without_executing_commands(self) -> None:
        assistant = Assistant()

        result = assistant.route_command("lock pc")

        self.assertEqual(result.intent, IntentType.LOCK_PC)
        self.assertIsInstance(result, IntentResult)


if __name__ == "__main__":
    unittest.main()
