"""Inactivity monitor.

Tracks user input events and notifies listeners when the vault has
been idle beyond the configured threshold.
"""

from __future__ import annotations

import logging
import time

from securevault.config.security_settings import SecuritySettings

logger = logging.getLogger(__name__)


class InactivityMonitor:
    """Monitors time since last user interaction."""

    def __init__(self, settings: SecuritySettings) -> None:
        self._timeout = settings.session_timeout_seconds
        self._last_activity: float = time.monotonic()

    @property
    def is_inactive(self) -> bool:
        return self.seconds_idle > self._timeout

    @property
    def seconds_idle(self) -> float:
        return time.monotonic() - self._last_activity

    def record_activity(self) -> None:
        """Reset the idle timer (call on every user input event)."""
        self._last_activity = time.monotonic()

    def reset(self) -> None:
        self._last_activity = time.monotonic()
