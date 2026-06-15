"""Lightweight dependency injection container.

Stores named singletons and resolves them at runtime.  The container does
**not** perform auto-wiring — each service is registered explicitly by
the startup manager.
"""

from __future__ import annotations

import logging
from typing import Any

from securevault.core.event_bus import EventBus

logger = logging.getLogger(__name__)


class DependencyContainer:
    """Simple service-locator / singleton registry."""

    def __init__(self, event_bus: EventBus | None = None) -> None:
        self._services: dict[str, Any] = {}
        self._event_bus = event_bus or EventBus()

    # Registration 
    def register(self, name: str, service: Any) -> None:
        """Register a named service instance."""
        if not name:
            raise ValueError("Service name must not be empty")
        self._services[name] = service
        logger.debug("Registered service: %s", name)

    # Resolution 
    def resolve(self, name: str) -> Any:
        """Return the registered service or raise *KeyError*."""
        try:
            return self._services[name]
        except KeyError:
            raise KeyError(f"Service '{name}' is not registered") from None

    def has(self, name: str) -> bool:
        return name in self._services

    def resolve_or_none(self, name: str) -> Any | None:
        """Return the registered service or *None* if not found."""
        return self._services.get(name)

    # Wiring 
    def wire(self) -> None:
        """Post-registration wiring hook (currently a no-op)."""
        logger.debug("Container wiring complete — %d services registered", len(self._services))

    # Teardown 
    def clear(self) -> None:
        self._services.clear()
        logger.debug("Container cleared")
