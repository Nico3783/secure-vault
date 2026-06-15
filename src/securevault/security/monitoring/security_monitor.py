"""Security monitoring — security monitor (delegates to monitoring.security_monitor)."""

from __future__ import annotations

from securevault.monitoring.security_monitor import SecurityMonitor as _SecurityMonitor
from securevault.monitoring.security_monitor import SecurityEvent as _SecurityEvent

SecurityMonitor = _SecurityMonitor
SecurityEvent = _SecurityEvent

__all__ = ["SecurityMonitor", "SecurityEvent"]
