"""Optional zero-cost Langfuse observability hook (no-op unless enabled)."""

import os
from typing import Any


class TracingHook:
    """Lightweight agent trace hook compatible with self-hosted MIT Langfuse."""

    def __init__(self) -> None:
        self.enabled = os.getenv("LANGFUSE_ENABLED", "false").lower() == "true"
        self.host = os.getenv("LANGFUSE_HOST", "http://localhost:3001")
        self._events: list[dict[str, Any]] = []

    def record(self, *, name: str, metadata: dict[str, Any] | None = None) -> dict[str, Any]:
        event = {"name": name, "metadata": metadata or {}, "forwarded": False}
        self._events.append(event)
        return event

    @property
    def status(self) -> dict[str, Any]:
        return {
            "enabled": self.enabled,
            "provider": "langfuse_self_hosted_mit" if self.enabled else "disabled_noop",
            "host": self.host if self.enabled else None,
        }


tracing_hook = TracingHook()
