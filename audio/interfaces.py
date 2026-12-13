"""Interfaces that keep audio input and output replaceable."""

from abc import ABC, abstractmethod

from .models import AudioData


class AudioInput(ABC):
    """Source of audio, such as a WAV file or a future microphone adapter."""

    @abstractmethod
    def read_audio(self) -> AudioData:
        """Read and return one audio sample."""


class AudioOutput(ABC):
    """Destination for audio, such as a future speaker adapter."""

    @abstractmethod
    def play_audio(self, audio: AudioData) -> None:
        """Send audio to the output device."""
