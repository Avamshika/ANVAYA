"""Tests for offline assistant intent routing."""

import unittest
from unittest.mock import patch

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

    def test_recognizes_each_supported_greeting(self) -> None:
        greetings = (
            "hi",
            "hello",
            "hey",
            "hey anvaya",
            "good morning",
            "good afternoon",
            "good evening",
            "namaste",
            "namaskaram",
            "నమస్కారం",
            "హాయ్",
            "హలో",
        )
        for greeting in greetings:
            with self.subTest(greeting=greeting):
                result = self.router.route(greeting)
                self.assertEqual(result.intent, IntentType.GREETING)
                self.assertTrue(result.response)

    def test_recognizes_every_added_volume_variation(self) -> None:
        examples = (
            ("turn up the volume", IntentType.INCREASE_VOLUME),
            ("turn the volume up", IntentType.INCREASE_VOLUME),
            ("raise the volume", IntentType.INCREASE_VOLUME),
            ("make it louder", IntentType.INCREASE_VOLUME),
            ("please increase volume", IntentType.INCREASE_VOLUME),
            ("increase the volume", IntentType.INCREASE_VOLUME),
            ("turn volume up", IntentType.INCREASE_VOLUME),
            ("volume penchandi", IntentType.INCREASE_VOLUME),
            ("volume konchem penchu", IntentType.INCREASE_VOLUME),
            ("konchem volume penchu", IntentType.INCREASE_VOLUME),
            ("sound penchandi", IntentType.INCREASE_VOLUME),
            ("sound ekkuva cheyyi", IntentType.INCREASE_VOLUME),
            ("వాల్యూమ్ పెంచు", IntentType.INCREASE_VOLUME),
            ("వాల్యూమ్ పెంచండి", IntentType.INCREASE_VOLUME),
            ("శబ్దం పెంచు", IntentType.INCREASE_VOLUME),
            ("turn down the volume", IntentType.DECREASE_VOLUME),
            ("turn the volume down", IntentType.DECREASE_VOLUME),
            ("lower the volume", IntentType.DECREASE_VOLUME),
            ("make it quieter", IntentType.DECREASE_VOLUME),
            ("please decrease volume", IntentType.DECREASE_VOLUME),
            ("decrease the volume", IntentType.DECREASE_VOLUME),
            ("turn volume down", IntentType.DECREASE_VOLUME),
            ("lower volume", IntentType.DECREASE_VOLUME),
            ("volume tagginchandi", IntentType.DECREASE_VOLUME),
            ("volume thagginchandi", IntentType.DECREASE_VOLUME),
            ("volume konchem tagginchu", IntentType.DECREASE_VOLUME),
            ("sound tagginchandi", IntentType.DECREASE_VOLUME),
            ("sound takkuva cheyyi", IntentType.DECREASE_VOLUME),
            ("వాల్యూమ్ తగ్గించు", IntentType.DECREASE_VOLUME),
            ("వాల్యూమ్ తగ్గించండి", IntentType.DECREASE_VOLUME),
            ("శబ్దం తగ్గించు", IntentType.DECREASE_VOLUME),
        )
        for phrase, expected_intent in examples:
            with self.subTest(phrase=phrase):
                self.assertEqual(self.router.route(phrase).intent, expected_intent)

    def test_recognizes_every_added_lock_and_time_variation(self) -> None:
        examples = (
            ("lock this pc", IntentType.LOCK_PC),
            ("lock my computer", IntentType.LOCK_PC),
            ("please lock the computer", IntentType.LOCK_PC),
            ("naa pc lock cheyyi", IntentType.LOCK_PC),
            ("naa computer lock cheyyi", IntentType.LOCK_PC),
            ("computer ni lock cheyyi", IntentType.LOCK_PC),
            ("పీసీ లాక్ చేయి", IntentType.LOCK_PC),
            ("కంప్యూటర్ లాక్ చేయి", IntentType.LOCK_PC),
            ("నా కంప్యూటర్ లాక్ చేయి", IntentType.LOCK_PC),
            ("what is the time", IntentType.TELL_TIME),
            ("what's the time", IntentType.TELL_TIME),
            ("what time is it now", IntentType.TELL_TIME),
            ("tell me the current time", IntentType.TELL_TIME),
            ("time entha ippudu", IntentType.TELL_TIME),
            ("ippudu time entha", IntentType.TELL_TIME),
            ("time cheppandi", IntentType.TELL_TIME),
            ("సమయం చెప్పు", IntentType.TELL_TIME),
            ("సమయం చెప్పండి", IntentType.TELL_TIME),
            ("ఇప్పుడు టైమ్ ఎంత", IntentType.TELL_TIME),
            ("టైమ్ ఎంత", IntentType.TELL_TIME),
        )
        for phrase, expected_intent in examples:
            with self.subTest(phrase=phrase):
                self.assertEqual(self.router.route(phrase).intent, expected_intent)

    def test_recognizes_new_english_and_mixed_open_phrases(self) -> None:
        examples = (
            ("could you open Calculator?", "Calculator"),
            ("can you start Notepad", "Notepad"),
            ("calculator open cheyyi", "calculator"),
            ("notepad తెరువు", "notepad"),
        )
        for phrase, application in examples:
            with self.subTest(phrase=phrase):
                result = self.router.route(phrase)
                self.assertEqual(result.intent, IntentType.OPEN_APPLICATION)
                self.assertEqual(result.parameters["application"], application)

    def test_recognizes_telugu_english_application_open_variations(self) -> None:
        examples = (
            ("Notepad open chey", "Notepad"),
            ("Notepad teruvu", "Notepad"),
            ("Notepad kholo", "Notepad"),
            ("Calculator open chey", "Calculator"),
            ("Calculator teruvu", "Calculator"),
            ("NOTEPAD TERUVU!", "NOTEPAD"),
            ("calculator KHOLO?", "calculator"),
        )
        for command, application in examples:
            with self.subTest(command=command):
                result = self.router.route(command)
                self.assertEqual(result.intent, IntentType.OPEN_APPLICATION)
                self.assertEqual(result.parameters, {"application": application})

    def test_recognizes_requested_natural_command_variations(self) -> None:
        examples = (
            ("Notepad open chey", IntentType.OPEN_APPLICATION, "Notepad"),
            ("time entha?", IntentType.TELL_TIME, None),
            ("Calculator open chey", IntentType.OPEN_APPLICATION, "Calculator"),
            ("VOLUME PENCHU", IntentType.INCREASE_VOLUME, None),
            ("volume tagginchu", IntentType.DECREASE_VOLUME, None),
            ("computer lock chey", IntentType.LOCK_PC, None),
        )
        for command, expected_intent, expected_application in examples:
            with self.subTest(command=command):
                result = self.router.route(command)
                self.assertEqual(result.intent, expected_intent)
                if expected_application is None:
                    self.assertEqual(result.parameters, {})
                else:
                    self.assertEqual(
                        result.parameters,
                        {"application": expected_application},
                    )

    def test_assistant_exposes_router_without_executing_commands(self) -> None:
        assistant = Assistant()

        result = assistant.route_command("lock pc")

        self.assertEqual(result.intent, IntentType.LOCK_PC)
        self.assertIsInstance(result, IntentResult)

    def test_greeting_returns_response_without_calling_windows_executor(self) -> None:
        assistant = Assistant()
        with patch.object(assistant._windows_executor, "execute") as execute:
            response = assistant.handle_command("hello")

        self.assertEqual(response.kind, "greeting")
        self.assertEqual(response.message, "Hello! How can I help you?")
        execute.assert_not_called()


if __name__ == "__main__":
    unittest.main()
