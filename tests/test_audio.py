"""Tests for audio models, interfaces, and WAV input."""

import tempfile
import unittest
import wave
from pathlib import Path

from audio.interfaces import AudioInput, AudioOutput
from audio.models import AudioData, AudioFormat
from audio.wav_input import WavFileInput
from speech.interfaces import SpeechRecognizer, SpeechSynthesizer


class AudioModelTests(unittest.TestCase):
    def test_audio_data_keeps_pcm_and_format_together(self) -> None:
        audio_format = AudioFormat(sample_rate=16_000, channels=1, sample_width=2)
        audio = AudioData(pcm_data=b"\x00\x01", format=audio_format)

        self.assertEqual(audio.pcm_data, b"\x00\x01")
        self.assertEqual(audio.format, audio_format)

    def test_audio_format_rejects_non_positive_values(self) -> None:
        for field_values in (
            {"sample_rate": 0, "channels": 1, "sample_width": 2},
            {"sample_rate": 16_000, "channels": 0, "sample_width": 2},
            {"sample_rate": 16_000, "channels": 1, "sample_width": 0},
        ):
            with self.subTest(field_values=field_values):
                with self.assertRaises(ValueError):
                    AudioFormat(**field_values)


class InterfaceTests(unittest.TestCase):
    def test_interfaces_require_implementations(self) -> None:
        interfaces = (
            AudioInput,
            AudioOutput,
            SpeechRecognizer,
            SpeechSynthesizer,
        )
        for interface in interfaces:
            with self.subTest(interface=interface.__name__):
                with self.assertRaises(TypeError):
                    interface()


class WavFileInputTests(unittest.TestCase):
    def test_reads_pcm_frames_and_format(self) -> None:
        frames = b"\x00\x00\x01\x00\x02\x00"
        with tempfile.TemporaryDirectory() as directory:
            wav_path = Path(directory) / "sample.wav"
            with wave.open(str(wav_path), "wb") as wav_file:
                wav_file.setnchannels(1)
                wav_file.setsampwidth(2)
                wav_file.setframerate(16_000)
                wav_file.writeframes(frames)

            audio = WavFileInput(wav_path).read_audio()

        self.assertEqual(audio.pcm_data, frames)
        self.assertEqual(
            audio.format,
            AudioFormat(sample_rate=16_000, channels=1, sample_width=2),
        )

    def test_missing_file_raises_file_not_found(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            missing_path = Path(directory) / "missing.wav"

            with self.assertRaises(FileNotFoundError):
                WavFileInput(missing_path).read_audio()


if __name__ == "__main__":
    unittest.main()
