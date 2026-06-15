"""Add credential dialog — form for creating a new credential entry."""

from __future__ import annotations

from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QTextEdit, QPushButton, QComboBox, QWidget, QFormLayout,
    QMessageBox,
)
from PyQt6.QtCore import Qt

from securevault.core.dependency_container import DependencyContainer


class AddCredentialDialog(QDialog):
    """Dialog for adding a new credential to the vault."""

    def __init__(self, container: DependencyContainer, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._container = container
        self.setWindowTitle("Add Credential")
        self.setMinimumWidth(450)
        self._build_ui()
        self._load_categories()

    def _build_ui(self) -> None:
        layout = QVBoxLayout(self)
        form = QFormLayout()

        self._title = QLineEdit()
        self._title.setPlaceholderText("e.g. GitHub")
        form.addRow("Title:", self._title)

        self._username = QLineEdit()
        self._username.setPlaceholderText("e.g. user@example.com")
        form.addRow("Username:", self._username)

        self._password = QLineEdit()
        self._password.setPlaceholderText("Password")
        self._password.setEchoMode(QLineEdit.EchoMode.Password)
        form.addRow("Password:", self._password)

        self._generate_btn = QPushButton("Generate")
        self._generate_btn.setFixedWidth(90)
        self._generate_btn.setStyleSheet(
            "QPushButton { background: #555; color: #ddd; border-radius: 4px; } "
            "QPushButton:hover { background: #666; }"
        )
        self._generate_btn.clicked.connect(self._on_generate_password)
        pw_row = QHBoxLayout()
        pw_row.addWidget(self._password)
        pw_row.addWidget(self._generate_btn)
        pw_container = QWidget()
        pw_container.setLayout(pw_row)
        form.addRow("Password:", pw_container)

        self._url = QLineEdit()
        self._url.setPlaceholderText("https://example.com")
        form.addRow("URL:", self._url)

        self._notes = QTextEdit()
        self._notes.setPlaceholderText("Optional notes...")
        self._notes.setMaximumHeight(80)
        form.addRow("Notes:", self._notes)

        self._category = QComboBox()
        self._category.addItem("No category", None)
        form.addRow("Category:", self._category)

        layout.addLayout(form)
        layout.addStretch()

        # Buttons
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        cancel = QPushButton("Cancel")
        cancel.clicked.connect(self.reject)
        btn_layout.addWidget(cancel)
        save = QPushButton("Save")
        save.setStyleSheet(
            "QPushButton { background: #4A90D9; color: white; border-radius: 6px; "
            "padding: 6px 20px; font-weight: bold; } "
            "QPushButton:hover { background: #3A7BC8; }"
        )
        save.clicked.connect(self._on_save)
        btn_layout.addWidget(save)
        layout.addLayout(btn_layout)

    def _load_categories(self) -> None:
        try:
            from securevault.vault.categories import CategoryRepository
            db = self._container.resolve("database_manager")
            repo = CategoryRepository(db)
            for cat in repo.list_all():
                self._category.addItem(cat.name, cat.id)
        except Exception:
            pass

    def _on_generate_password(self) -> None:
        try:
            from securevault.tools.password_generator import PasswordGenerator
            gen = PasswordGenerator()
            pw = gen.generate(length=20)
            self._password.setText(pw)
            self._password.setEchoMode(QLineEdit.EchoMode.Normal)
        except Exception:
            import secrets
            import string
            alphabet = string.ascii_letters + string.digits + "!@#$%^&*"
            pw = ''.join(secrets.choice(alphabet) for _ in range(20))
            self._password.setText(pw)

    def _on_save(self) -> None:
        title = self._title.text().strip()
        if not title:
            QMessageBox.warning(self, "Validation", "Title is required.")
            return

        username = self._username.text().strip()
        password = self._password.text()
        url = self._url.text().strip()
        notes = self._notes.toPlainText().strip()
        cat_id = self._category.currentData()

        try:
            from securevault.vault.credential_service import CredentialService
            from securevault.vault.credential_repository import CredentialRepository
            from securevault.auth.session_manager import SessionManager
            from securevault.crypto.xchacha20.xchacha_service import XChaCha20Service
            from securevault.crypto.random.nonce_generator import NonceGenerator

            db = self._container.resolve("database_manager")
            session = self._container.resolve_or_none("session_manager") or SessionManager()
            xchacha = self._container.resolve("xchacha_service")

            svc = CredentialService(
                repo=CredentialRepository(db),
                session=session,
                crypto=xchacha,
                nonce_gen=NonceGenerator(),
            )
            svc.add_credential(
                title=title, username=username, password_plaintext=password,
                url=url, notes_plaintext=notes, category_id=cat_id,
            )
            self.accept()
        except PermissionError as exc:
            QMessageBox.warning(self, "Vault Locked", str(exc))
        except Exception as exc:
            QMessageBox.warning(self, "Error", f"Failed to save: {exc}")
