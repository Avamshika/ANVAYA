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
    UNKNOWN = "unknown"


@dataclass(frozen=True)
class IntentResult:
    """Structured result returned after routing a command."""

    intent: IntentType
    parameters: dict[str, str] = field(default_factory=dict)


class IntentRouter:
    """Match a small set of English and Telugu-English command phrases."""

    _PHRASES: tuple[tuple[IntentType, tuple[str, ...]], ...] = (
        (
            IntentType.INCREASE_VOLUME,
            (
                "increase volume",
                "volume up",
                "volume penchu",
                "sound penchu",
                "volume ekkuva cheyyi",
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
                "system lock cheyyi",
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
            ),
        ),
    )
    _OPEN_PATTERN = re.compile(
        r"^(?:please\s+)?(?:open|start|launch)\s+(?:the\s+)?(.+?)\s*[.!?]*$",
        re.IGNORECASE,
    )

    def route(self, command: str) -> IntentResult:
        """Return the matching intent and its parameters, without acting."""
        if not isinstance(command, str):
            raise TypeError("command must be a string")

        normalized = " ".join(command.casefold().strip().split())
        normalized = normalized.rstrip(".!?").strip()
        for intent, phrases in self._PHRASES:
            if normalized in phrases:
                return IntentResult(intent=intent)

        open_match = self._OPEN_PATTERN.fullmatch(command.strip())
        if open_match:
            application_name = open_match.group(1).strip()
            if application_name:
                return IntentResult(
                    intent=IntentType.OPEN_APPLICATION,
                    parameters={"application": application_name},
                )

        return IntentResult(intent=IntentType.UNKNOWN)
