"""Fixed application names accepted by the Windows dry-run executor."""

from types import MappingProxyType
from typing import Mapping


# Values are display-only action descriptions. User input is never treated as
# an executable path or command.
APPLICATION_ALLOWLIST: Mapping[str, str] = MappingProxyType(
    {
        "notepad": "Open Windows Notepad (notepad.exe)",
        "calculator": "Open Windows Calculator (calc.exe)",
    }
)
