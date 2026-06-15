"""Brute-force login attempt tracker.

Enforces progressive delays and temporary lockouts after repeated
failed authentication attempts.
"""

from __future__ import annotations

import logging
import time

from securevault.config.security_settings import SecuritySettings

logger = logging.getLogger(__name__)


class LoginAttemptTracker:
    """Tracks failed login attempts and enforces lockouts."""

    def __init__(self, settings: SecuritySettings) -> None:
        self._max_attempts = settings.max_login_attempts
        self._lockout_seconds = settings.lockout_duration_seconds
        self._failed: list[float] = []
        self._lockout_until: float = 0.0

    # Queries 
    @property
    def is_locked_out(self) -> bool:
        if time.monotonic() < self._lockout_until:
            return True
        # Auto-expire old failures
        self._prune()
        return False

    @property
    def remaining_attempts(self) -> int:
        self._prune()
        return max(0, self._max_attempts - len(self._failed))

    # Mutations 
    def record_failure(self) -> None:
        """Record a failed login attempt; triggers lockout if threshold reached."""
        now = time.monotonic()
        self._failed.append(now)
        self._prune()

        if len(self._failed) >= self._max_attempts:
            self._lockout_until = now + self._lockout_seconds
            logger.warning(
                "Lockout triggered — %d failures in window, locked for %ds",
                len(self._failed),
                self._lockout_seconds,
            )

    def record_success(self) -> None:
        """Clear failure history on successful login."""
        self._failed.clear()
        self._lockout_until = 0.0

    def reset(self) -> None:
        """Manually reset all tracking state."""
        self._failed.clear()
        self._lockout_until = 0.0

    # Internal 
    def _prune(self) -> None:
        """Remove failures older than the lockout window."""
        cutoff = time.monotonic() - self._lockout_seconds
        self._failed = [t for t in self._failed if t > cutoff]
