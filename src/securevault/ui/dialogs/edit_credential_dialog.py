"""Edit credential dialog — form for updating an existing credential."""

from __future__ import annotations

from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QTextEdit, QPushButton, QComboBox, QWidget, QFormLayout,
    QMessageBox,
)
from PyQt6.QtCore import Qt

from securevault.core.dependency_container import DependencyContainer


class EditCredentialDialog(QDialog):
    """Dialog for editing an existing credential."""

    def __init__(
        self,
        container: DependencyContainer,
        credential_id: str,
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self._container = container
        self._cred_id = credential_id
        self.setWindowTitle("Edit Credential")
        self.setMinimumWidth(450)
        self._build_ui()
        self._load_credential()
        self._load_categories()

    def _build_ui(self) -> None:
        layout = QVBoxLayout(self)
        form = QFormLayout()

        self._title = QLineEdit()
        form.addRow("Title:", self._title)

        self._username = QLineEdit()
        form.addRow("Username:", self._username)

        self._password = QLineEdit()
        self._password.setEchoMode(QLineEdit.EchoMode.Password)
        form.addRow("Password:", self._password)

        self._show_pw = QPushButton("Show")
        self._show_pw.setFixedWidth(60)
        self._show_pw.setCheckable(True)
        self._show_pw.toggled.connect(
            lambda checked: self._password.setEchoMode(
                QLineEdit.EchoMode.Normal if checked else QLineEdit.EchoMode.Password
            )
        )
        pw_row = QHBoxLayout()
        pw_row.addWidget(self._password)
        pw_row.addWidget(self._show_pw)
        pw_container = QWidget()
        pw_container.setLayout(pw_row)
        form.addRow("Password:", pw_container)

        self._url = QLineEdit()
        form.addRow("URL:", self._url)

        self._notes = QTextEdit()
        self._notes.setMaximumHeight(80)
        form.addRow("Notes:", self._notes)

        self._category = QComboBox()
        self._category.addItem("No category", None)
        form.addRow("Category:", self._category)

        layout.addLayout(form)
        layout.addStretch()

        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        cancel = QPushButton("Cancel")
        cancel.clicked.connect(self.reject)
        btn_layout.addWidget(cancel)
        save = QPushButton("Save Changes")
        save.setStyleSheet(
            "QPushButton { background: #4A90D9; color: white; border-radius: 6px; "
            "padding: 6px 20px; font-weight: bold; } "
            "QPushButton:hover { background: #3A7BC8; }"
        )
        save.clicked.connect(self._on_save)
        btn_layout.addWidget(save)
        layout.addLayout(btn_layout)

    def _load_credential(self) -> None:
        try:
            from securevault.vault.credential_repository import CredentialRepository
            db = self._container.resolve("database_manager")
            repo = CredentialRepository(db)
            cred = repo.get(self._cred_id)
            if cred:
                self._title.setText(cred.title)
                self._username.setText(cred.username)
                self._url.setText(cred.url)
        except Exception:
            pass

    def _load_categories(self) -> None:
        try:
            from securevault.vault.categories import CategoryRepository
            db = self._container.resolve("database_manager")
            repo = CategoryRepository(db)
            for cat in repo.list_all():
                self._category.addItem(cat.name, cat.id)
        except Exception:
            pass

    def _on_save(self) -> None:
        title = self._title.text().strip()
        if not title:
            QMessageBox.warning(self, "Validation", "Title is required.")
            return

        try:
            from securevault.vault.credential import Credential
            from securevault.vault.credential_repository import CredentialRepository
            from securevault.vault.credential_service import CredentialService
            from securevault.auth.session_manager import SessionManager
            from securevault.crypto.xchacha20.xchacha_service import XChaCha20Service
            from securevault.crypto.random.nonce_generator import NonceGenerator

            db = self._container.resolve("database_manager")
            repo = CredentialRepository(db)
            session = self._container.resolve_or_none("session_manager") or SessionManager()
            xchacha = self._container.resolve("xchacha_service")

            cred = repo.get(self._cred_id)
            if cred is None:
                QMessageBox.warning(self, "Error", "Credential not found.")
                return

            cred.title = title
            cred.username = self._username.text().strip()
            cred.url = self._url.text().strip()
            cred.category_id = self._category.currentData()

            # Re-encrypt password if changed
            new_pw = self._password.text()
            if new_pw:
                from securevault.crypto.random.nonce_generator import NonceGenerator as NG
                nonce = NG().xchacha20_nonce()
                cred.password_encrypted = xchacha.encrypt(
                    session.session_key or b'\x00' * 32, new_pw.encode("utf-8"), nonce
                )

            # Re-encrypt notes if changed
            new_notes = self._notes.toPlainText().strip()
            if new_notes:
                nonce = NonceGenerator().xchacha20_nonce()
                cred.notes_encrypted = xchacha.encrypt(
                    session.session_key or b'\x00' * 32, new_notes.encode("utf-8"), nonce
                )

            repo.update(cred)
            self.accept()
        except PermissionError as exc:
            QMessageBox.warning(self, "Vault Locked", str(exc))
        except Exception as exc:
            QMessageBox.warning(self, "Error", f"Failed to save: {exc}")
