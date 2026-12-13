"""Tests for one-shot voice command coordination."""

import unittest

from assistant import Assistant
from assistant.voice import VoiceCommandCoordinator
from audio.interfaces import AudioInput
from audio.models import AudioData, AudioFormat
from speech.interfaces import SpeechRecognizer
from tools.windows.executor import ExecutionResult, ExecutionStatus


class FakeAudioInput(AudioInput):
    def __init__(self, audio: AudioData) -> None:
        self.audio = audio
        self.read_count = 0

    def read_audio(self) -> AudioData:
        self.read_count += 1
        return self.audio


class FakeSpeechRecognizer(SpeechRecognizer):
    def __init__(self, transcript: str) -> None:
        self.transcript = transcript
        self.received_audio: AudioData | None = None

    def transcribe(self, audio: AudioData) -> str:
        self.received_audio = audio
        return self.transcript


class VoiceCommandCoordinatorTests(unittest.TestCase):
    def setUp(self) -> None:
        self.audio = AudioData(
            pcm_data=b"\x00\x00\x01\x00",
            format=AudioFormat(sample_rate=16_000, channels=1, sample_width=2),
        )

    def test_transcribes_one_sample_and_handles_nonempty_command(self) -> None:
        audio_input = FakeAudioInput(self.audio)
        recognizer = FakeSpeechRecognizer("open Notepad")
        assistant = Assistant()
        coordinator = VoiceCommandCoordinator(audio_input, recognizer, assistant)

        result = coordinator.process_once()

        self.assertEqual(audio_input.read_count, 1)
        self.assertIs(recognizer.received_audio, self.audio)
        self.assertEqual(result.transcript, "open Notepad")
        self.assertIsInstance(result.assistant_result, ExecutionResult)
        self.assertEqual(result.assistant_result.status, ExecutionStatus.DRY_RUN)
        self.assertEqual(
            result.assistant_result.planned_action,
            "Open Windows Notepad (notepad.exe)",
        )

    def test_empty_transcript_skips_assistant_command(self) -> None:
        audio_input = FakeAudioInput(self.audio)
        recognizer = FakeSpeechRecognizer("")
        assistant = Assistant()
        assistant.handle_command = self.fail  # type: ignore[method-assign]
        coordinator = VoiceCommandCoordinator(audio_input, recognizer, assistant)

        result = coordinator.process_once()

        self.assertEqual(audio_input.read_count, 1)
        self.assertEqual(result.transcript, "")
        self.assertIsNone(result.assistant_result)

    def test_whitespace_transcript_is_ignored(self) -> None:
        audio_input = FakeAudioInput(self.audio)
        recognizer = FakeSpeechRecognizer("  \t\n")
        assistant = Assistant()
        assistant.handle_command = self.fail  # type: ignore[method-assign]
        coordinator = VoiceCommandCoordinator(audio_input, recognizer, assistant)

        result = coordinator.process_once()

        self.assertEqual(result.transcript, "  \t\n")
        self.assertIsNone(result.assistant_result)


if __name__ == "__main__":
    unittest.main()
