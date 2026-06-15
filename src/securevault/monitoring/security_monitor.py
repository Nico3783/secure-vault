"""Security event monitoring."""

from __future__ import annotations

import logging
from dataclasses import dataclass, field
from datetime import datetime, timezone

from securevault.database.connection import DatabaseManager

logger = logging.getLogger(__name__)


@dataclass
class SecurityEvent:
    """A detected security-relevant event."""

    event_type: str
    severity: str
    description: str
    timestamp: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    details: dict = field(default_factory=dict)


class SecurityMonitor:
    """Detects and records security anomalies."""

    def __init__(self, db: DatabaseManager) -> None:
        self._db = db
        self._events: list[SecurityEvent] = []

    def detect_anomalies(self) -> list[SecurityEvent]:
        """Scan recent audit log for suspicious patterns."""
        events: list[SecurityEvent] = []

        # Check for repeated failed logins
        rows = self._db.execute_fetchall(
            """
            SELECT COUNT(*) FROM audit_log
            WHERE event_type = 'failed_login'
              AND timestamp > datetime('now', '-1 hour')
            """
        )
        if rows and rows[0][0] >= 5:
            events.append(SecurityEvent(
                event_type="brute_force_suspected",
                severity="high",
                description=f"{rows[0][0]} failed logins in the last hour",
            ))

        # Check for off-hours access (before 6am or after 11pm UTC)
        now = datetime.now(timezone.utc)
        if now.hour < 6 or now.hour >= 23:
            events.append(SecurityEvent(
                event_type="off_hours_access",
                severity="medium",
                description=f"Vault accessed at {now.strftime('%H:%M')} UTC",
            ))

        self._events.extend(events)
        return events

    def recent_events(self, limit: int = 50) -> list[SecurityEvent]:
        return self._events[-limit:]
