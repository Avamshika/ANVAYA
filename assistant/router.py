"""Small offline rule-based router for initial assistant intents."""

from dataclasses import dataclass, field
from enum import Enum
import re


class IntentType(str, Enum):
    """Intent labels understood by the initial offline router."""

    OPEN_APPLICATION = "open_application"
    INCREASE_VOLUME = "increase_volume"
    DECREASE_VOLUME = "decrease_volume"
    LOCK_PC = "lock_pc"
    TELL_TIME = "tell_time"
    GREETING = "greeting"
    UNKNOWN = "unknown"


@dataclass(frozen=True)
class IntentResult:
    """Structured result returned after routing a command."""

    intent: IntentType
    parameters: dict[str, str] = field(default_factory=dict)
    response: str | None = None


class IntentRouter:
    """Match a small set of English and Telugu-English command phrases."""

    _GREETINGS: dict[str, str] = {
        "hi": "Hello! How can I help you?",
        "hello": "Hello! How can I help you?",
        "hey": "Hello! How can I help you?",
        "hey anvaya": "Hello! How can I help you?",
        "good morning": "Good morning! How can I help you?",
        "good afternoon": "Good afternoon! How can I help you?",
        "good evening": "Good evening! How can I help you?",
        "namaste": "Namaste! How can I help you?",
        "namaskaram": "నమస్కారం! నేను ఎలా సహాయపడగలను?",
        "నమస్కారం": "నమస్కారం! నేను ఎలా సహాయపడగలను?",
        "హాయ్": "నమస్కారం! నేను ఎలా సహాయపడగలను?",
        "హలో": "నమస్కారం! నేను ఎలా సహాయపడగలను?",
    }
    _PHRASES: tuple[tuple[IntentType, tuple[str, ...]], ...] = (
        (
            IntentType.INCREASE_VOLUME,
            (
                "increase volume",
                "volume up",
                "volume penchu",
                "sound penchu",
                "volume ekkuva cheyyi",
                "turn up the volume",
                "turn the volume up",
                "raise the volume",
                "make it louder",
                "please increase volume",
                "increase the volume",
                "turn volume up",
                "volume penchandi",
                "volume konchem penchu",
                "konchem volume penchu",
                "sound penchandi",
                "sound ekkuva cheyyi",
                "వాల్యూమ్ పెంచు",
                "వాల్యూమ్ పెంచండి",
                "శబ్దం పెంచు",
            ),
        ),
        (
            IntentType.DECREASE_VOLUME,
            (
                "decrease volume",
                "volume down",
                "volume tagginchu",
                "volume thagginchu",
                "sound tagginchu",
                "volume takkuva cheyyi",
                "turn down the volume",
                "turn the volume down",
                "lower the volume",
                "make it quieter",
                "please decrease volume",
                "decrease the volume",
                "turn volume down",
                "lower volume",
                "volume tagginchandi",
                "volume thagginchandi",
                "volume konchem tagginchu",
                "sound tagginchandi",
                "sound takkuva cheyyi",
                "వాల్యూమ్ తగ్గించు",
                "వాల్యూమ్ తగ్గించండి",
                "శబ్దం తగ్గించు",
            ),
        ),
        (
            IntentType.LOCK_PC,
            (
                "lock pc",
                "lock my pc",
                "lock computer",
                "pc lock cheyyi",
                "computer lock cheyyi",
                "computer lock chey",
                "system lock cheyyi",
                "lock this pc",
                "lock my computer",
                "please lock the computer",
                "naa pc lock cheyyi",
                "naa computer lock cheyyi",
                "computer ni lock cheyyi",
                "పీసీ లాక్ చేయి",
                "కంప్యూటర్ లాక్ చేయి",
                "నా కంప్యూటర్ లాక్ చేయి",
            ),
        ),
        (
            IntentType.TELL_TIME,
            (
                "what time is it",
                "tell me the time",
                "current time",
                "time cheppu",
                "time entha",
                "time entha ayyindi",
                "what is the time",
                "what's the time",
                "what time is it now",
                "tell me the current time",
                "time entha ippudu",
                "ippudu time entha",
                "time cheppandi",
                "సమయం చెప్పు",
                "సమయం చెప్పండి",
                "ఇప్పుడు టైమ్ ఎంత",
                "టైమ్ ఎంత",
            ),
        ),
    )
    _OPEN_PATTERN = re.compile(
        r"^(?:(?:please|could you|can you)\s+)?"
        r"(?:open|start|launch)\s+(?:the\s+)?(.+?)\s*[.!?]*$",
        re.IGNORECASE,
    )
    _MIXED_OPEN_PATTERN = re.compile(
        r"^(.+?)\s+(?:open\s+(?:cheyyi|chey|cheyyandi)|teruvu|kholo|తెరువు)\s*[.!?]*$",
        re.IGNORECASE,
    )

    def route(self, command: str) -> IntentResult:
        """Return the matching intent and its parameters, without acting."""
        if not isinstance(command, str):
            raise TypeError("command must be a string")

        normalized = " ".join(command.casefold().strip().split())
        normalized = normalized.rstrip(".,!?").strip()

        greeting = self._GREETINGS.get(normalized)
        if greeting is not None:
            return IntentResult(intent=IntentType.GREETING, response=greeting)

        for intent, phrases in self._PHRASES:
            if normalized in phrases:
                return IntentResult(intent=intent)

        open_match = self._OPEN_PATTERN.fullmatch(command.strip())
        if open_match is None:
            open_match = self._MIXED_OPEN_PATTERN.fullmatch(command.strip())
        if open_match:
            application_name = open_match.group(1).strip()
            if application_name:
                return IntentResult(
                    intent=IntentType.OPEN_APPLICATION,
                    parameters={"application": application_name},
                )

        return IntentResult(intent=IntentType.UNKNOWN)
