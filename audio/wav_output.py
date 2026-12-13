"""WAV file output adapter implemented with Python's standard library."""

import wave
from os import PathLike
from pathlib import Path

from .interfaces import AudioOutput
from .models import AudioData, AudioFormat


class WavFileOutput(AudioOutput):
    """Write audio samples to an uncompressed PCM WAV file."""

    def __init__(self, file_path: str | PathLike[str]) -> None:
        self.file_path = Path(file_path)

    def play_audio(self, audio: AudioData) -> None:
        """Write the audio frames and their format to the destination file."""
        self._validate_audio(audio)

        try:
            with self.file_path.open("wb") as raw_file:
                with wave.open(raw_file, "wb") as wav_file:
                    wav_file.setnchannels(audio.format.channels)
                    wav_file.setsampwidth(audio.format.sample_width)
                    wav_file.setframerate(audio.format.sample_rate)
                    wav_file.writeframes(audio.pcm_data)
        except OSError as error:
            raise OSError(
                f"Could not write WAV file '{self.file_path}': {error}"
            ) from error

    @staticmethod
    def _validate_audio(audio: AudioData) -> None:
        """Check that the sample can be represented as PCM WAV frames."""
        if not isinstance(audio, AudioData):
            raise TypeError("audio must be an AudioData instance")
        if not isinstance(audio.format, AudioFormat):
            raise TypeError("audio.format must be an AudioFormat instance")
        if not isinstance(audio.pcm_data, bytes):
            raise TypeError("audio.pcm_data must be bytes")
        if audio.format.sample_width > 4:
            raise ValueError("WAV PCM sample_width must be between 1 and 4 bytes")

        frame_width = audio.format.channels * audio.format.sample_width
        if len(audio.pcm_data) % frame_width != 0:
            raise ValueError(
                "PCM data length must contain complete frames for the audio format"
            )
