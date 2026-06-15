"""Login window — master password entry and vault unlock."""

from __future__ import annotations

import logging
from typing import Callable

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QLineEdit, QPushButton,
    QFrame, QSizePolicy,
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont

from securevault.constants import APP_NAME, LOGIN_TITLE, WINDOW_MIN_WIDTH, WINDOW_MIN_HEIGHT
from securevault.core.dependency_container import DependencyContainer

logger = logging.getLogger(__name__)


class LoginWindow(QWidget):
    """First screen the user sees — asks for the master password."""

    login_success = pyqtSignal()

    def __init__(
        self,
        container: DependencyContainer,
        on_success: Callable[[], None],
    ) -> None:
        super().__init__()
        self._container = container
        self._on_success = on_success
        self.login_success.connect(on_success)

        self.setWindowTitle(LOGIN_TITLE)
        self.setMinimumSize(480, 380)
        self._build_ui()

    # UI construction 
    def _build_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.setSpacing(16)

        # App name
        title = QLabel(APP_NAME)
        title.setFont(QFont("Segoe UI", 24, QFont.Weight.Bold))
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet("color: #4A90D9;")
        layout.addWidget(title)

        subtitle = QLabel("Enter your master password to unlock")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        subtitle.setStyleSheet("color: #999; font-size: 11px;")
        layout.addWidget(subtitle)

        layout.addSpacing(20)

        # Password field
        self._password_input = QLineEdit()
        self._password_input.setPlaceholderText("Master password")
        self._password_input.setEchoMode(QLineEdit.EchoMode.Password)
        self._password_input.setMinimumHeight(40)
        self._password_input.setStyleSheet(
            "QLineEdit { border: 1px solid #555; border-radius: 6px; "
            "padding: 8px 12px; font-size: 13px; background: #2a2a2a; color: #ddd; }"
        )
        self._password_input.returnPressed.connect(self._on_unlock)
        layout.addWidget(self._password_input)

        # Error label
        self._error_label = QLabel("")
        self._error_label.setStyleSheet("color: #e74c3c; font-size: 11px;")
        self._error_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._error_label.setVisible(False)
        layout.addWidget(self._error_label)

        layout.addSpacing(8)

        # Unlock button
        self._unlock_btn = QPushButton("Unlock")
        self._unlock_btn.setMinimumHeight(42)
        self._unlock_btn.setStyleSheet(
            "QPushButton { background: #4A90D9; color: white; border-radius: 6px; "
            "font-weight: bold; font-size: 13px; } "
            "QPushButton:hover { background: #3A7BC8; } "
            "QPushButton:pressed { background: #2D6CB5; }"
        )
        self._unlock_btn.clicked.connect(self._on_unlock)
        layout.addWidget(self._unlock_btn)

        layout.addStretch()

        # Version
        from securevault.constants import APP_VERSION
        version_label = QLabel(f"v{APP_VERSION}")
        version_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        version_label.setStyleSheet("color: #666; font-size: 10px;")
        layout.addWidget(version_label)

    # Actions 
    def _on_unlock(self) -> None:
        password = self._password_input.text().strip()
        if not password:
            self._show_error("Please enter your master password")
            return

        try:
            self._attempt_unlock(password)
        except Exception as exc:
            logger.exception("Unlock failed")
            self._show_error(f"Unlock failed: {exc}")

    def _attempt_unlock(self, password: str) -> None:
        from securevault.crypto.argon2.argon2_service import Argon2Service
        from securevault.auth.master_password_service import MasterPasswordService
        from securevault.auth.session_manager import SessionManager

        argon2 = self._container.resolve("argon2_service")
        db = self._container.resolve("database_manager")

        master_svc = MasterPasswordService(db=db, argon2=argon2)
        session_mgr = self._container.resolve_or_none("session_manager")

        if session_mgr is None:
            from securevault.config.security_settings import SecuritySettings
            session_mgr = SessionManager(settings=SecuritySettings())
            self._container.register("session_manager", session_mgr)

        # First-time setup: no master password exists yet → create one
        if not master_svc.is_set():
            master_svc.create(password)
            logger.info("Master password created (first-time setup)")
            self.login_success.emit()
            return

        success = master_svc.verify(password)

        if success:
            logger.info("Master password verified")
            self.login_success.emit()
        else:
            self._show_error("Incorrect master password")

    def _show_error(self, msg: str) -> None:
        self._error_label.setText(msg)
        self._error_label.setVisible(True)
