"""Lightweight publish/subscribe event bus.

Used for decoupled communication between application layers (e.g. the
authentication module broadcasting a *locked* event that the UI subscribes to).
"""

from __future__ import annotations

import logging
from collections import defaultdict
from typing import Any, Callable

logger = logging.getLogger(__name__)

# Type alias for subscriber callbacks
Subscriber = Callable[..., None]


class EventBus:
    """Simple synchronous event bus."""

    def __init__(self) -> None:
        self._subscribers: dict[str, list[Subscriber]] = defaultdict(list)

    def subscribe(self, event: str, callback: Subscriber) -> None:
        """Register *callback* to be called when *event* is published."""
        self._subscribers[event].append(callback)
        logger.debug("Subscriber added for event '%s'", event)

    def unsubscribe(self, event: str, callback: Subscriber) -> None:
        """Remove a previously registered callback."""
        try:
            self._subscribers[event].remove(callback)
        except ValueError:
            logger.warning("Subscriber not found for event '%s'", event)

    def publish(self, event: str, **kwargs: Any) -> None:
        """Publish an event to all registered subscribers."""
        logger.debug("Publishing event '%s'", event)
        for callback in self._subscribers.get(event, []):
            try:
                callback(**kwargs)
            except Exception:
                logger.exception("Subscriber error for event '%s'", event)
