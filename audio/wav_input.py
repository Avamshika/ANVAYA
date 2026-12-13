"""WAV file input adapter implemented with Python's standard library."""

import wave
from os import PathLike
from pathlib import Path

from .interfaces import AudioInput
from .models import AudioData, AudioFormat


class WavFileInput(AudioInput):
    """Read all frames from an uncompressed WAV file as raw PCM data."""

    def __init__(self, file_path: str | PathLike[str]) -> None:
        self.file_path = Path(file_path)

    def read_audio(self) -> AudioData:
        """Open the WAV file and return its frames and audio format."""
        with wave.open(str(self.file_path), "rb") as wav_file:
            if wav_file.getcomptype() != "NONE":
                raise ValueError("Only uncompressed PCM WAV files are supported")

            audio_format = AudioFormat(
                sample_rate=wav_file.getframerate(),
                channels=wav_file.getnchannels(),
                sample_width=wav_file.getsampwidth(),
            )
            pcm_data = wav_file.readframes(wav_file.getnframes())

        return AudioData(pcm_data=pcm_data, format=audio_format)
