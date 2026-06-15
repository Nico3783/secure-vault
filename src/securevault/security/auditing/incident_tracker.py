"""Security auditing — incident tracker."""

from __future__ import annotations

import logging
from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum

logger = logging.getLogger(__name__)


class Severity(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


@dataclass
class Incident:
    """A tracked security incident."""
    id: str
    title: str
    severity: Severity
    description: str
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    resolved: bool = False
    resolved_at: datetime | None = None
    notes: list[str] = field(default_factory=list)


class IncidentTracker:
    """Tracks security incidents in memory for the session."""

    def __init__(self) -> None:
        self._incidents: list[Incident] = []
        self._counter = 0

    def create(self, title: str, severity: Severity, description: str = "") -> Incident:
        """Log a new incident and return it."""
        self._counter += 1
        inc = Incident(
            id=f"INC-{self._counter:04d}",
            title=title,
            severity=severity,
            description=description,
        )
        self._incidents.append(inc)
        logger.warning("Incident created: %s [%s] %s", inc.id, severity.value, title)
        return inc

    def resolve(self, incident_id: str, note: str = "") -> None:
        """Mark an incident as resolved."""
        for inc in self._incidents:
            if inc.id == incident_id:
                inc.resolved = True
                inc.resolved_at = datetime.now(timezone.utc)
                if note:
                    inc.notes.append(note)
                logger.info("Incident %s resolved", incident_id)
                return
        logger.warning("Incident %s not found", incident_id)

    def add_note(self, incident_id: str, note: str) -> None:
        for inc in self._incidents:
            if inc.id == incident_id:
                inc.notes.append(note)
                return

    def open_incidents(self) -> list[Incident]:
        return [i for i in self._incidents if not i.resolved]

    def all_incidents(self) -> list[Incident]:
        return list(self._incidents)
