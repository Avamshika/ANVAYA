"""Fixed application names accepted by the Windows dry-run executor."""

from dataclasses import dataclass
from types import MappingProxyType
from typing import Mapping


@dataclass(frozen=True)
class ApplicationTarget:
    """A display name and optional fixed executable path."""

    display_name: str
    executable_path: str | None = None


NOTEPAD_EXECUTABLE_PATH = r"C:\Windows\System32\notepad.exe"

# User input is only a lookup key. It is never used as an executable path.
APPLICATION_ALLOWLIST: Mapping[str, ApplicationTarget] = MappingProxyType(
    {
        "notepad": ApplicationTarget(
            display_name="Open Windows Notepad (notepad.exe)",
            executable_path=NOTEPAD_EXECUTABLE_PATH,
        ),
        "calculator": ApplicationTarget(
            display_name="Open Windows Calculator (calc.exe)"
        ),
    }
)
