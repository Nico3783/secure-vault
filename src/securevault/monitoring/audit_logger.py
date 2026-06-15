"""Audit logging service.

Records all security-relevant actions to the audit_log table.
"""

from __future__ import annotations

import json
import logging
from datetime import datetime, timezone

from securevault.database.connection import DatabaseManager

logger = logging.getLogger(__name__)


class AuditLogger:
    """Writes structured audit events to the database."""

    def __init__(self, db: DatabaseManager) -> None:
        self._db = db

    def log(
        self,
        event_type: str,
        details: dict | None = None,
        severity: str = "info",
        user: str = "local",
    ) -> None:
        """Record an audit event."""
        now = datetime.now(timezone.utc).isoformat()
        details_json = json.dumps(details or {})

        self._db.execute_write(
            """
            INSERT INTO audit_log (event_type, details, severity, timestamp, user)
            VALUES (?, ?, ?, ?, ?)
            """,
            (event_type, details_json, severity, now, user),
        )
        logger.debug("Audit event: %s [%s]", event_type, severity)

    # Convenience methods 
    def log_login(self, success: bool, method: str = "master_password") -> None:
        self.log("login", {"success": success, "method": method},
                 severity="info" if success else "warning")

    def log_lock(self) -> None:
        self.log("vault_lock", {"action": "lock"}, severity="info")

    def log_unlock(self) -> None:
        self.log("vault_unlock", {"action": "unlock"}, severity="info")

    def log_credential_created(self, credential_id: str, title: str) -> None:
        self.log("credential_created", {"id": credential_id, "title": title})

    def log_credential_accessed(self, credential_id: str, title: str) -> None:
        self.log("credential_accessed", {"id": credential_id, "title": title})

    def log_credential_deleted(self, credential_id: str, title: str) -> None:
        self.log("credential_deleted", {"id": credential_id, "title": title},
                 severity="warning")

    def log_password_changed(self) -> None:
        self.log("master_password_changed", severity="warning")

    def log_backup_created(self, path: str) -> None:
        self.log("backup_created", {"path": path})

    def log_export(self, count: int, format: str) -> None:
        self.log("export", {"count": count, "format": format})

    def log_import(self, count: int, format: str) -> None:
        self.log("import", {"count": count, "format": format})

    def log_failed_attempt(self, reason: str = "wrong_password") -> None:
        self.log("failed_login", {"reason": reason}, severity="warning")

    def log_lockout(self, duration_seconds: int) -> None:
        self.log("lockout", {"duration_seconds": duration_seconds}, severity="error")
