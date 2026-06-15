"""Security auditing — security event definitions."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum


class EventType(str, Enum):
    LOGIN_SUCCESS = "login_success"
    LOGIN_FAILURE = "login_failure"
    VAULT_UNLOCK = "vault_unlock"
    VAULT_LOCK = "vault_lock"
    CREDENTIAL_CREATED = "credential_created"
    CREDENTIAL_ACCESSED = "credential_accessed"
    CREDENTIAL_UPDATED = "credential_updated"
    CREDENTIAL_DELETED = "credential_deleted"
    MASTER_PASSWORD_CHANGED = "master_password_changed"
    BACKUP_CREATED = "backup_created"
    BACKUP_RESTORED = "backup_restored"
    EXPORT = "export"
    IMPORT = "import"
    LOCKOUT = "lockout"
    CLIPBOARD_COPY = "clipboard_copy"
    SETTINGS_CHANGED = "settings_changed"
    BRUTE_FORCE_DETECTED = "brute_force_detected"
    OFF_HOURS_ACCESS = "off_hours_access"


@dataclass
class SecurityEvent:
    """Immutable record of a security-relevant event."""
    event_type: EventType
    severity: str = "info"
    description: str = ""
    details: dict = field(default_factory=dict)
    timestamp: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
