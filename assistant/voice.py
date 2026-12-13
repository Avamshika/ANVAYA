"""One-shot coordination of audio transcription and assistant commands."""

from dataclasses import dataclass

from audio.interfaces import AudioInput
from assistant.core import Assistant, AssistantResponse
from speech.interfaces import SpeechRecognizer
from tools.windows.executor import ExecutionResult


@dataclass(frozen=True)
class VoiceCommandResult:
    """Transcript and optional result from handling the recognized command."""

    transcript: str
    assistant_result: ExecutionResult | AssistantResponse | None


class VoiceCommandCoordinator:
    """Read and handle one audio sample through injected interfaces."""

    def __init__(
        self,
        audio_input: AudioInput,
        recognizer: SpeechRecognizer,
        assistant: Assistant,
    ) -> None:
        self.audio_input = audio_input
        self.recognizer = recognizer
        self.assistant = assistant

    def process_once(self) -> VoiceCommandResult:
        """Transcribe one audio sample and handle its non-empty transcript."""
        audio = self.audio_input.read_audio()
        transcript = self.recognizer.transcribe(audio)
        if not transcript.strip():
            return VoiceCommandResult(
                transcript=transcript,
                assistant_result=None,
            )

        assistant_result = self.assistant.handle_command(transcript)
        return VoiceCommandResult(
            transcript=transcript,
            assistant_result=assistant_result,
        )
