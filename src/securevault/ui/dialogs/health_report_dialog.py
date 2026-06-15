"""Health report dialog — password health audit overview."""

from __future__ import annotations

from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QTextEdit, QWidget,
)
from PyQt6.QtCore import Qt

from securevault.core.dependency_container import DependencyContainer


class HealthReportDialog(QDialog):
    """Displays a summary of vault password health."""

    def __init__(self, container: DependencyContainer, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._container = container
        self.setWindowTitle("Password Health Report")
        self.setMinimumSize(500, 400)
        self._build_ui()
        self._run_audit()

    def _build_ui(self) -> None:
        layout = QVBoxLayout(self)

        self._report = QTextEdit()
        self._report.setReadOnly(True)
        self._report.setStyleSheet(
            "QTextEdit { background: #1a1a1a; color: #ddd; font-family: Consolas, monospace; "
            "padding: 12px; border: 1px solid #444; }"
        )
        layout.addWidget(self._report)

        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        close_btn = QPushButton("Close")
        close_btn.clicked.connect(self.accept)
        btn_layout.addWidget(close_btn)
        layout.addLayout(btn_layout)

    def _run_audit(self) -> None:
        try:
            from securevault.tools.strength_checker import StrengthChecker
            from securevault.tools.duplicate_detector import DuplicateDetector
            from securevault.tools.reuse_detector import ReuseDetector
            from securevault.vault.credential_repository import CredentialRepository

            db = self._container.resolve("database_manager")
            repo = CredentialRepository(db)
            creds = repo.list_all()

            checker = StrengthChecker()
            detector = DuplicateDetector()
            reuse = ReuseDetector()

            report_lines = ["=== SecureVault Password Health Report ===\n"]
            report_lines.append(f"Total credentials: {len(creds)}\n")

            # Strength analysis
            weak = 0
            for c in creds:
                if c.password_encrypted:
                    try:
                        from securevault.auth.session_manager import SessionManager
                        from securevault.crypto.xchacha20.xchacha_service import XChaCha20Service
                        session = self._container.resolve_or_none("session_manager")
                        if session and session.session_key:
                            pw = XChaCha20Service().decrypt(session.session_key, c.password_encrypted)
                            result = checker.check(pw.decode("utf-8"))
                            if result.get("score", 100) < 50:
                                weak += 1
                    except Exception:
                        pass

            report_lines.append(f"Weak passwords: {weak}")
            report_lines.append(f"Strong passwords: {len(creds) - weak}\n")

            report_lines.append("=== Recommendations ===")
            if weak > 0:
                report_lines.append(f"  - {weak} credentials have weak passwords")
            report_lines.append("  - Use unique passwords for each account")
            report_lines.append("  - Enable 2FA where possible")
            report_lines.append("  - Review and update passwords regularly")

            self._report.setPlainText("\n".join(report_lines))
        except Exception as exc:
            self._report.setPlainText(f"Failed to run health audit:\n{exc}")
