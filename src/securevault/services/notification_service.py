"""Notification service — UI toast and status-bar notifications."""

from __future__ import annotations

import logging
from typing import Callable

logger = logging.getLogger(__name__)


class NotificationLevel:
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"
    SUCCESS = "success"


class NotificationService:
    """Dispatches user-facing notifications to the UI layer."""

    def __init__(self) -> None:
        self._listeners: list[Callable[[str, str], None]] = []

    def notify(self, message: str, level: str = NotificationLevel.INFO) -> None:
        """Send a notification to all registered listeners."""
        logger.debug("[%s] %s", level, message)
        for listener in self._listeners:
            try:
                listener(message, level)
            except Exception:
                logger.exception("Notification listener failed")

    def add_listener(self, callback: Callable[[str, str], None]) -> None:
        self._listeners.append(callback)

    def remove_listener(self, callback: Callable[[str, str], None]) -> None:
        self._listeners = [l for l in self._listeners if l is not callback]
