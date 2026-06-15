"""Security auditing — audit logger (delegates to monitoring.audit_logger)."""

from __future__ import annotations

from securevault.monitoring.audit_logger import AuditLogger as _AuditLogger

# Re-export for security.auditing package compatibility
AuditLogger = _AuditLogger

__all__ = ["AuditLogger"]
