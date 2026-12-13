"""Minimal assistant core with no external or device integrations."""


class Assistant:
    """Represent the assistant while its capabilities are being built."""

    def status_message(self) -> str:
        """Return a clear status without claiming unsupported capabilities."""
        return "Assistant core is ready; no capabilities are enabled yet."
