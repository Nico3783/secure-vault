"""Security monitoring — anomaly detector."""

from __future__ import annotations

import logging
from dataclasses import dataclass, field
from datetime import datetime, timezone

logger = logging.getLogger(__name__)


@dataclass
class Anomaly:
    """A detected anomalous pattern."""
    pattern: str
    severity: str
    description: str
    timestamp: datetime = field(default_factory=lambda: datetime.now(timezone.utc))


class AnomalyDetector:
    """Detects anomalous patterns from audit log data."""

    def __init__(self, failed_threshold: int = 5, window_hours: int = 1) -> None:
        self._failed_threshold = failed_threshold
        self._window_hours = window_hours

    def check_brute_force(self, failed_count: int) -> Anomaly | None:
        """Check if failed login count exceeds threshold."""
        if failed_count >= self._failed_threshold:
            return Anomaly(
                pattern="brute_force",
                severity="high",
                description=f"{failed_count} failed logins in {self._window_hours}h window",
            )
        return None

    def check_off_hours(self, hour: int | None = None) -> Anomaly | None:
        """Check if access occurred outside normal hours (before 6am or after 11pm UTC)."""
        h = hour if hour is not None else datetime.now(timezone.utc).hour
        if h < 6 or h >= 23:
            return Anomaly(
                pattern="off_hours",
                severity="medium",
                description=f"Activity at {h:02d}:00 UTC (outside normal hours)",
            )
        return None

    def check_unusual_volume(self, event_count: int, expected_max: int = 100) -> Anomaly | None:
        if event_count > expected_max:
            return Anomaly(
                pattern="high_volume",
                severity="medium",
                description=f"{event_count} events exceeds expected max of {expected_max}",
            )
        return None
