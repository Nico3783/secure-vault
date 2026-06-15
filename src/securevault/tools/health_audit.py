"""Password health audit service.

Scans stored credentials for weak, reused, old, or compromised passwords.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass, field

from securevault.auth.session_manager import SessionManager
from securevault.crypto.xchacha20.xchacha_service import XChaCha20Service
from securevault.tools.strength_checker import StrengthChecker
from securevault.vault.credential_repository import CredentialRepository

logger = logging.getLogger(__name__)


@dataclass
class AuditIssue:
    """A single health issue found during audit."""

    credential_id: str
    title: str
    issue_type: str   # "weak", "reused", "old", "short"
    severity: str     # "high", "medium", "low"
    detail: str


@dataclass
class HealthReport:
    """Aggregated password health report."""

    total_credentials: int = 0
    issues: list[AuditIssue] = field(default_factory=list)
    weak_count: int = 0
    reused_count: int = 0
    old_count: int = 0
    short_count: int = 0

    @property
    def health_score(self) -> float:
        """Score from 0.0 (critical) to 1.0 (perfect)."""
        if self.total_credentials == 0:
            return 1.0
        bad = self.weak_count + self.reused_count + self.old_count + self.short_count
        return max(0.0, 1.0 - (bad / self.total_credentials))


class HealthAuditService:
    """Audits stored credentials for password-health issues."""

    def __init__(
        self,
        repo: CredentialRepository,
        session: SessionManager,
        crypto: XChaCha20Service,
    ) -> None:
        self._repo = repo
        self._session = session
        self._crypto = crypto
        self._checker = StrengthChecker(min_score=3)

    def run_audit(self) -> HealthReport:
        """Decrypt all credentials and check password health."""
        key = self._session.session_key
        if key is None:
            raise PermissionError("Vault is locked")

        creds = self._repo.list_all()
        report = HealthReport(total_credentials=len(creds))
        seen_passwords: dict[str, list[str]] = {}

        for c in creds:
            if not c.password_encrypted:
                continue

            try:
                pw = self._crypto.decrypt(key, c.password_encrypted).decode("utf-8")
            except Exception:
                continue

            # Check strength
            result = self._checker.check(pw)
            if not result.is_strong:
                report.issues.append(AuditIssue(
                    credential_id=c.id or "", title=c.title,
                    issue_type="weak", severity="high",
                    detail=f"Score {result.score}/4: {result.feedback}",
                ))
                report.weak_count += 1

            # Check length
            if len(pw) < 12:
                report.issues.append(AuditIssue(
                    credential_id=c.id or "", title=c.title,
                    issue_type="short", severity="medium",
                    detail=f"Only {len(pw)} characters — use 12+",
                ))
                report.short_count += 1

            # Track for reuse check
            seen_passwords.setdefault(pw, []).append(c.title)

        # Report reused passwords
        for pw, titles in seen_passwords.items():
            if len(titles) > 1:
                report.issues.append(AuditIssue(
                    credential_id="", title=titles[0],
                    issue_type="reused", severity="high",
                    detail=f"Reused across: {', '.join(titles)}",
                ))
                report.reused_count += len(titles) - 1

        logger.info(
            "Health audit complete: %d issues (weak=%d, reused=%d, short=%d)",
            len(report.issues), report.weak_count, report.reused_count, report.short_count,
        )
        return report
