"""Date/time utility functions."""

from __future__ import annotations

from datetime import datetime, timezone, timedelta


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


def to_iso(dt: datetime) -> str:
    return dt.isoformat()


def from_iso(s: str) -> datetime:
    return datetime.fromisoformat(s)


def elapsed_seconds(dt: datetime) -> float:
    delta = utc_now() - dt
    return delta.total_seconds()


def is_recent(dt: datetime, within_seconds: float = 3600) -> bool:
    return elapsed_seconds(dt) < within_seconds


def format_duration(seconds: float) -> str:
    if seconds < 60:
        return f"{seconds:.0f}s"
    if seconds < 3600:
        return f"{seconds / 60:.0f}m"
    if seconds < 86400:
        return f"{seconds / 3600:.0f}h"
    return f"{seconds / 86400:.0f}d"
