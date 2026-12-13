"""Mocked tests for the whisper.cpp command-line adapter."""

import json
import subprocess
import unittest
import wave
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from audio.models import AudioData, AudioFormat
from speech.interfaces import SpeechRecognizer
from speech.whisper_cpp import WhisperCppRecognizer


_FORMAT = AudioFormat(sample_rate=16_000, channels=1, sample_width=2)
_AUDIO = AudioData(pcm_data=b"\x00\x00\x01\x00", format=_FORMAT)


class WhisperCppRecognizerTests(unittest.TestCase):
    def make_recognizer(self, language: str = "auto") -> WhisperCppRecognizer:
        return WhisperCppRecognizer(
            executable_path="C:/whisper/whisper-cli.exe",
            model_path="C:/whisper/models/ggml-base.bin",
            language=language,
        )

    def write_json_output(self, command: list[str], output: object) -> None:
        output_prefix = Path(command[command.index("-of") + 1])
        output_path = output_prefix.with_suffix(".json")
        output_path.write_text(json.dumps(output, ensure_ascii=False), encoding="utf-8")

    def test_implements_speech_recognizer(self) -> None:
        self.assertIsInstance(self.make_recognizer(), SpeechRecognizer)

    def test_transcribe_writes_wav_runs_cli_and_preserves_telugu(self) -> None:
        expected = " Hello, నేను వచ్చాను."

        def run_cli(command: list[str], **kwargs: object) -> SimpleNamespace:
            self.assertEqual(command[0], "C:/whisper/whisper-cli.exe")
            self.assertEqual(command[command.index("-m") + 1], "C:/whisper/models/ggml-base.bin")
            self.assertEqual(command[command.index("-l") + 1], "auto")
            self.assertIn("-oj", command)
            self.assertFalse(kwargs["shell"])

            wav_path = Path(command[command.index("-f") + 1])
            with wave.open(str(wav_path), "rb") as wav_file:
                self.assertEqual(wav_file.getnchannels(), 1)
                self.assertEqual(wav_file.getframerate(), 16_000)
                self.assertEqual(wav_file.getsampwidth(), 2)
                self.assertEqual(wav_file.readframes(wav_file.getnframes()), _AUDIO.pcm_data)

            self.write_json_output(
                command,
                {"transcription": [{"text": " Hello, "}, {"text": "నేను వచ్చాను."}]},
            )
            return SimpleNamespace(returncode=0, stdout=b"", stderr=b"")

        with patch("speech.whisper_cpp.subprocess.run", side_effect=run_cli) as run_mock:
            transcript = self.make_recognizer().transcribe(_AUDIO)

        self.assertEqual(transcript, expected.strip())
        run_mock.assert_called_once()

    def test_accepts_only_supported_language_values(self) -> None:
        for language in ("en", "te", "auto"):
            with self.subTest(language=language):
                self.make_recognizer(language)

        with self.assertRaisesRegex(ValueError, "language must be one of"):
            self.make_recognizer("fr")

    def test_rejects_unsupported_audio_formats_without_running_cli(self) -> None:
        unsupported_formats = (
            AudioFormat(sample_rate=8_000, channels=1, sample_width=2),
            AudioFormat(sample_rate=16_000, channels=2, sample_width=2),
            AudioFormat(sample_rate=16_000, channels=1, sample_width=1),
        )
        with patch("speech.whisper_cpp.subprocess.run") as run_mock:
            for audio_format in unsupported_formats:
                with self.subTest(audio_format=audio_format):
                    with self.assertRaisesRegex(ValueError, "mono, 16 kHz, 16-bit"):
                        self.make_recognizer().transcribe(
                            AudioData(pcm_data=b"\x00\x00", format=audio_format)
                        )

        run_mock.assert_not_called()

    def test_rejects_incomplete_16_bit_pcm_sample(self) -> None:
        audio = AudioData(pcm_data=b"\x00", format=_FORMAT)
        with patch("speech.whisper_cpp.subprocess.run") as run_mock:
            with self.assertRaisesRegex(ValueError, "complete 16-bit samples"):
                self.make_recognizer().transcribe(audio)

        run_mock.assert_not_called()

    def test_raises_runtime_error_when_cli_fails(self) -> None:
        with patch(
            "speech.whisper_cpp.subprocess.run",
            return_value=SimpleNamespace(returncode=2, stdout=b"", stderr=b"model error"),
        ):
            with self.assertRaisesRegex(RuntimeError, "code 2: model error"):
                self.make_recognizer().transcribe(_AUDIO)

    def test_raises_file_not_found_when_json_output_is_missing(self) -> None:
        with patch(
            "speech.whisper_cpp.subprocess.run",
            return_value=SimpleNamespace(returncode=0, stdout=b"", stderr=b""),
        ):
            with self.assertRaisesRegex(FileNotFoundError, "expected JSON output"):
                self.make_recognizer().transcribe(_AUDIO)

    def test_raises_clear_error_for_invalid_json(self) -> None:
        def write_invalid_json(command: list[str], **_: object) -> SimpleNamespace:
            output_prefix = Path(command[command.index("-of") + 1])
            output_prefix.with_suffix(".json").write_text("{invalid", encoding="utf-8")
            return SimpleNamespace(returncode=0, stdout=b"", stderr=b"")

        with patch("speech.whisper_cpp.subprocess.run", side_effect=write_invalid_json):
            with self.assertRaisesRegex(ValueError, "invalid JSON"):
                self.make_recognizer().transcribe(_AUDIO)

    def test_raises_clear_error_for_invalid_json_shape(self) -> None:
        def write_bad_shape(command: list[str], **_: object) -> SimpleNamespace:
            self.write_json_output(command, {"transcription": [{"text": 5}]})
            return SimpleNamespace(returncode=0, stdout=b"", stderr=b"")

        with patch("speech.whisper_cpp.subprocess.run", side_effect=write_bad_shape):
            with self.assertRaisesRegex(ValueError, "segment 0 must contain text"):
                self.make_recognizer().transcribe(_AUDIO)


if __name__ == "__main__":
    unittest.main()
