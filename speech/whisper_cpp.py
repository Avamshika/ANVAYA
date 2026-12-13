"""Adapter for running the whisper.cpp command-line recognizer."""

import json
import subprocess
import tempfile
import wave
from os import PathLike
from pathlib import Path
from typing import Any

from audio.models import AudioData, AudioFormat

from .interfaces import SpeechRecognizer


_SUPPORTED_FORMAT = AudioFormat(sample_rate=16_000, channels=1, sample_width=2)
_SUPPORTED_LANGUAGES = {"en", "te", "auto"}


class WhisperCppRecognizer(SpeechRecognizer):
    """Transcribe audio by invoking a local whisper.cpp executable.

    The executable and multilingual model are supplied by the caller. This
    adapter does not download either one.
    """

    def __init__(
        self,
        executable_path: str | PathLike[str],
        model_path: str | PathLike[str],
        language: str = "auto",
    ) -> None:
        if language not in _SUPPORTED_LANGUAGES:
            choices = ", ".join(sorted(_SUPPORTED_LANGUAGES))
            raise ValueError(f"language must be one of: {choices}")

        self.executable_path = str(executable_path)
        self.model_path = str(model_path)
        self.language = language

    def transcribe(self, audio: AudioData) -> str:
        """Run whisper.cpp and return the concatenated transcript text."""
        if audio.format != _SUPPORTED_FORMAT:
            raise ValueError(
                "WhisperCppRecognizer requires mono, 16 kHz, 16-bit PCM audio"
            )
        if len(audio.pcm_data) % _SUPPORTED_FORMAT.sample_width != 0:
            raise ValueError("PCM data length must contain complete 16-bit samples")

        with tempfile.TemporaryDirectory(prefix="anvaya-whisper-") as temp_dir:
            temp_path = Path(temp_dir)
            wav_path = temp_path / "input.wav"
            output_prefix = temp_path / "transcription"
            json_path = output_prefix.with_suffix(".json")

            self._write_wav(wav_path, audio)
            command = [
                self.executable_path,
                "-m",
                self.model_path,
                "-f",
                str(wav_path),
                "-l",
                self.language,
                "-oj",
                "-of",
                str(output_prefix),
            ]
            result = subprocess.run(
                command,
                shell=False,
                capture_output=True,
            )

            if result.returncode != 0:
                stderr = result.stderr.decode("utf-8", errors="replace").strip()
                detail = f": {stderr}" if stderr else ""
                raise RuntimeError(
                    f"whisper.cpp exited with code {result.returncode}{detail}"
                )
            if not json_path.is_file():
                raise FileNotFoundError(
                    f"whisper.cpp did not create the expected JSON output: {json_path.name}"
                )

            try:
                with json_path.open("r", encoding="utf-8") as json_file:
                    output: Any = json.load(json_file)
            except json.JSONDecodeError as error:
                raise ValueError("whisper.cpp produced invalid JSON output") from error

            return self._extract_transcript(output)

    @staticmethod
    def _write_wav(file_path: Path, audio: AudioData) -> None:
        """Write the validated PCM sample to a temporary WAV file."""
        with wave.open(str(file_path), "wb") as wav_file:
            wav_file.setnchannels(_SUPPORTED_FORMAT.channels)
            wav_file.setsampwidth(_SUPPORTED_FORMAT.sample_width)
            wav_file.setframerate(_SUPPORTED_FORMAT.sample_rate)
            wav_file.writeframes(audio.pcm_data)

    @staticmethod
    def _extract_transcript(output: Any) -> str:
        """Validate whisper.cpp's JSON shape and combine transcript segments."""
        if not isinstance(output, dict):
            raise ValueError("whisper.cpp JSON output must be an object")

        segments = output.get("transcription")
        if not isinstance(segments, list):
            raise ValueError(
                "whisper.cpp JSON output is missing a transcription segment list"
            )

        segment_texts: list[str] = []
        for index, segment in enumerate(segments):
            if not isinstance(segment, dict) or not isinstance(
                segment.get("text"), str
            ):
                raise ValueError(
                    f"whisper.cpp JSON segment {index} must contain text"
                )
            segment_texts.append(segment["text"])

        return "".join(segment_texts).strip()
