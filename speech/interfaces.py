"""Interfaces for converting between audio and text."""

from abc import ABC, abstractmethod

from audio.models import AudioData


class SpeechRecognizer(ABC):
    """Convert an audio sample into recognized text."""

    @abstractmethod
    def transcribe(self, audio: AudioData) -> str:
        """Return the words recognized in the supplied audio."""


class SpeechSynthesizer(ABC):
    """Convert text into generated audio data."""

    @abstractmethod
    def synthesize(self, text: str) -> AudioData:
        """Generate audio for the supplied text."""
