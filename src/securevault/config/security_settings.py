"""Security-related configuration."""

from __future__ import annotations

from dataclasses import dataclass

from securevault.constants import (
    SESSION_TIMEOUT_SECONDS,
    MAX_FAILED_LOGINS,
    LOCKOUT_DURATION_SECONDS,
    CLIPBOARD_CLEAR_SECONDS,
)


@dataclass
class SecuritySettings:
    """Tuneable security parameters."""

    session_timeout_seconds: int = SESSION_TIMEOUT_SECONDS
    max_failed_logins: int = MAX_FAILED_LOGINS
    lockout_duration_seconds: int = LOCKOUT_DURATION_SECONDS
    clipboard_clear_seconds: int = CLIPBOARD_CLEAR_SECONDS
    require_master_password_change: bool = False
    min_master_password_length: int = 8
