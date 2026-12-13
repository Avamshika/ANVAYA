"""Tests for writing WAV files with the standard-library adapter."""

import tempfile
import unittest
from pathlib import Path

from audio.models import AudioData, AudioFormat
from audio.wav_input import WavFileInput
from audio.wav_output import WavFileOutput


class WavFileOutputTests(unittest.TestCase):
    def test_writes_audio_that_can_be_read_back(self) -> None:
        audio = AudioData(
            pcm_data=b"\x00\x00\x01\x00\x02\x00\x03\x00",
            format=AudioFormat(sample_rate=22_050, channels=2, sample_width=2),
        )

        with tempfile.TemporaryDirectory() as directory:
            wav_path = Path(directory) / "output.wav"
            WavFileOutput(wav_path).play_audio(audio)
            restored_audio = WavFileInput(wav_path).read_audio()

        self.assertEqual(restored_audio, audio)

    def test_rejects_non_audio_data(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            output = WavFileOutput(Path(directory) / "output.wav")

            with self.assertRaisesRegex(TypeError, "AudioData"):
                output.play_audio(b"not audio")  # type: ignore[arg-type]

    def test_rejects_non_bytes_pcm_data(self) -> None:
        audio = AudioData(
            pcm_data="not bytes",  # type: ignore[arg-type]
            format=AudioFormat(sample_rate=16_000, channels=1, sample_width=2),
        )
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaisesRegex(TypeError, "pcm_data must be bytes"):
                WavFileOutput(Path(directory) / "output.wav").play_audio(audio)

    def test_rejects_incomplete_pcm_frame(self) -> None:
        audio = AudioData(
            pcm_data=b"\x00\x00\x01\x00\x02\x00",
            format=AudioFormat(sample_rate=16_000, channels=2, sample_width=2),
        )
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaisesRegex(ValueError, "complete frames"):
                WavFileOutput(Path(directory) / "output.wav").play_audio(audio)

    def test_reports_destination_file_errors_clearly(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            missing_parent = Path(directory) / "missing" / "output.wav"
            output = WavFileOutput(missing_parent)
            audio = AudioData(
                pcm_data=b"\x00\x00",
                format=AudioFormat(sample_rate=16_000, channels=1, sample_width=2),
            )

            with self.assertRaisesRegex(OSError, "Could not write WAV file"):
                output.play_audio(audio)


if __name__ == "__main__":
    unittest.main()
