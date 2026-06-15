"""Auto-lock service.

Periodically checks session activity and locks the vault when the
inactivity timeout is exceeded.
"""

from __future__ import annotations

import logging
import threading

from securevault.auth.session_manager import SessionManager

logger = logging.getLogger(__name__)


class AutoLockService:
    """Runs a background timer to lock an idle vault."""

    def __init__(self, session_mgr: SessionManager, check_interval: float = 5.0) -> None:
        self._session = session_mgr
        self._check_interval = check_interval
        self._timer: threading.Timer | None = None
        self._running = False

    def start(self) -> None:
        """Begin periodic inactivity checks."""
        if self._running:
            return
        self._running = True
        self._schedule_check()

    def stop(self) -> None:
        """Cancel the periodic check."""
        self._running = False
        if self._timer is not None:
            self._timer.cancel()
            self._timer = None

    def _schedule_check(self) -> None:
        if not self._running:
            return
        self._timer = threading.Timer(self._check_interval, self._check)
        self._timer.daemon = True
        self._timer.start()

    def _check(self) -> None:
        if not self._running:
            return
        if self._session.is_unlocked and self._session.is_expired():
            logger.info("Auto-lock: session expired, locking vault")
            self._session.lock()
        self._schedule_check()
