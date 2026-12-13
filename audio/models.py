"""Small, dependency-free data structures for audio samples."""

from dataclasses import dataclass


@dataclass(frozen=True)
class AudioFormat:
    """Describe the format of uncompressed PCM audio data."""

    sample_rate: int
    channels: int
    sample_width: int

    def __post_init__(self) -> None:
        """Reject format values that cannot describe audio samples."""
        if self.sample_rate <= 0:
            raise ValueError("sample_rate must be greater than zero")
        if self.channels <= 0:
            raise ValueError("channels must be greater than zero")
        if self.sample_width <= 0:
            raise ValueError("sample_width must be greater than zero")


@dataclass(frozen=True)
class AudioData:
    """Raw PCM frames and the format needed to interpret them."""

    pcm_data: bytes
    format: AudioFormat
