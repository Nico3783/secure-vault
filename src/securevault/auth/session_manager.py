"""Session manager.

Controls the in-memory session state: whether the vault is unlocked,
the current session timeout, and the derived encryption key held only
in RAM for the duration of the session.
"""

from __future__ import annotations

import logging
import time
from dataclasses import dataclass, field
from datetime import datetime, timezone

from securevault.config.security_settings import SecuritySettings
from securevault.crypto.key_management.memory_wiping import secure_zero

logger = logging.getLogger(__name__)


@dataclass
class Session:
    """Immutable snapshot of the current vault session."""

    is_active: bool = False
    started_at: datetime | None = None
    last_activity: float = 0.0
    # The DEK is kept only in memory, never serialised
    _dek: bytearray | None = field(default=None, repr=False, compare=False)


class SessionManager:
    """Manages the unlocked vault session."""

    def __init__(self, settings: SecuritySettings) -> None:
        self._settings = settings
        self._session = Session()

    # Queries 
    @property
    def is_unlocked(self) -> bool:
        return self._session.is_active

    @property
    def session_key(self) -> bytes | None:
        """Return the in-memory DEK or *None* if vault is locked."""
        if not self._session.is_active or self._session._dek is None:
            return None
        return bytes(self._session._dek)

    # Mutations 
    def unlock(self, dek: bytes) -> None:
        """Start a session with the given data-encryption key."""
        if self._session.is_active:
            logger.warning("Session already active — overwriting")
            self.lock()

        self._session = Session(
            is_active=True,
            started_at=datetime.now(timezone.utc),
            last_activity=time.monotonic(),
            _dek=bytearray(dek),
        )
        logger.info("Vault session unlocked")

    def lock(self) -> None:
        """Wipe the in-memory key and deactivate the session."""
        if self._session._dek is not None:
            secure_zero([self._session._dek])
        self._session = Session()
        logger.info("Vault session locked")

    def touch(self) -> None:
        """Update last-activity timestamp (call on every user action)."""
        self._session.last_activity = time.monotonic()

    def is_expired(self) -> bool:
        """Return True if the session has exceeded the inactivity timeout."""
        if not self._session.is_active:
            return False
        elapsed = time.monotonic() - self._session.last_activity
        return elapsed > self._settings.session_timeout_seconds
