"""Dashboard window — main credential management screen."""

from __future__ import annotations

import logging
from typing import Callable

from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QLineEdit, QTableWidget, QTableWidgetItem,
    QHeaderView, QMenuBar, QStatusBar, QMessageBox, QMenu,
    QAbstractItemView,
)
from PyQt6.QtCore import Qt, QSize
from PyQt6.QtGui import QAction, QIcon

from securevault.constants import APP_NAME, DASHBOARD_TITLE, WINDOW_MIN_WIDTH, WINDOW_MIN_HEIGHT
from securevault.core.dependency_container import DependencyContainer

logger = logging.getLogger(__name__)


class DashboardWindow(QMainWindow):
    """Main application window showing credential list and actions."""

    def __init__(
        self,
        container: DependencyContainer,
        on_logout: Callable[[], None],
        on_quit: Callable[[], None],
    ) -> None:
        super().__init__()
        self._container = container
        self._on_logout = on_logout
        self._on_quit = on_quit

        self.setWindowTitle(DASHBOARD_TITLE)
        self.setMinimumSize(WINDOW_MIN_WIDTH, WINDOW_MIN_HEIGHT)
        self._build_ui()
        self._load_credentials()

    # UI 
    def _build_ui(self) -> None:
        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QVBoxLayout(central)

        # Toolbar
        toolbar = QHBoxLayout()
        self._search_input = QLineEdit()
        self._search_input.setPlaceholderText("Search credentials...")
        self._search_input.setMinimumHeight(34)
        self._search_input.setStyleSheet(
            "QLineEdit { border: 1px solid #555; border-radius: 6px; "
            "padding: 6px 10px; background: #2a2a2a; color: #ddd; }"
        )
        self._search_input.textChanged.connect(self._on_search)
        toolbar.addWidget(self._search_input, stretch=1)

        add_btn = QPushButton("+ Add")
        add_btn.setMinimumHeight(34)
        add_btn.setStyleSheet(
            "QPushButton { background: #4A90D9; color: white; border-radius: 6px; "
            "font-weight: bold; padding: 0 16px; } "
            "QPushButton:hover { background: #3A7BC8; }"
        )
        add_btn.clicked.connect(self._on_add_credential)
        toolbar.addWidget(add_btn)

        settings_btn = QPushButton("Settings")
        settings_btn.setMinimumHeight(34)
        settings_btn.setStyleSheet(
            "QPushButton { background: #555; color: #ddd; border-radius: 6px; padding: 0 12px; } "
            "QPushButton:hover { background: #666; }"
        )
        settings_btn.clicked.connect(self._on_settings)
        toolbar.addWidget(settings_btn)

        main_layout.addLayout(toolbar)

        # Credentials table
        self._table = QTableWidget()
        self._table.setColumnCount(4)
        self._table.setHorizontalHeaderLabels(["Title", "Username", "URL", "Category"])
        self._table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        self._table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        self._table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        self._table.horizontalHeader().setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)
        self._table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self._table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self._table.setStyleSheet(
            "QTableWidget { background: #232323; color: #ddd; gridline-color: #444; "
            "border: none; } "
            "QHeaderView::section { background: #2e2e2e; color: #ccc; padding: 6px; "
            "border: 1px solid #444; }"
        )
        self._table.doubleClicked.connect(self._on_copy_password)
        self._table.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self._table.customContextMenuRequested.connect(self._on_context_menu)
        main_layout.addWidget(self._table)

        # Status bar
        self._status = QStatusBar()
        self.setStatusBar(self._status)
        self._status.showMessage("Ready")

    # Data loading 
    def _load_credentials(self, query: str = "") -> None:
        try:
            from securevault.vault.credential_repository import CredentialRepository
            from securevault.vault.search import SearchFilters
            from securevault.vault.search_service import SearchServiceProxy

            db = self._container.resolve("database_manager")
            repo = CredentialRepository(db)
            search = SearchServiceProxy(SearchServiceProxy.__init__.__defaults__[0] if False else SearchServiceProxy._SearchProxy__search if hasattr(SearchServiceProxy, '_SearchProxy__search') else None)  # noqa

            # Simpler: use repo directly
            if query:
                creds = repo.search(query)
            else:
                creds = repo.list_all()

            self._table.setRowCount(len(creds))
            for i, c in enumerate(creds):
                self._table.setItem(i, 0, QTableWidgetItem(c.title))
                self._table.setItem(i, 1, QTableWidgetItem(c.username))
                self._table.setItem(i, 2, QTableWidgetItem(c.url))
                self._table.setItem(i, 3, QTableWidgetItem(c.category_id or ""))
                self._table.item(i, 0).setData(Qt.ItemDataRole.UserRole, c.id)

            self._status.showMessage(f"{len(creds)} credentials loaded")
        except Exception as exc:
            logger.exception("Failed to load credentials")
            self._status.showMessage(f"Error: {exc}")

    # Slots 
    def _on_search(self, text: str) -> None:
        self._load_credentials(query=text)

    def _on_add_credential(self) -> None:
        from securevault.ui.dialogs.add_credential_dialog import AddCredentialDialog
        dlg = AddCredentialDialog(self._container, parent=self)
        if dlg.exec():
            self._load_credentials()

    def _on_copy_password(self) -> None:
        row = self._table.currentRow()
        if row < 0:
            return
        cred_id = self._table.item(row, 0).data(Qt.ItemDataRole.UserRole)
        if not cred_id:
            return
        try:
            from securevault.vault.credential_service import CredentialService
            from securevault.vault.credential_repository import CredentialRepository

            db = self._container.resolve("database_manager")
            session = self._container.resolve_or_none("session_manager")
            xchacha = self._container.resolve("xchacha_service")
            from securevault.crypto.random.nonce_generator import NonceGenerator
            repo = CredentialRepository(db)
            svc = CredentialService(repo=repo, session=session, crypto=xchacha, nonce_gen=NonceGenerator())
            data = svc.get_credential(cred_id)
            if data and "password" in data:
                from securevault.ui.clipboard_manager import ClipboardManager
                from securevault.config.security_settings import SecuritySettings
                clip = ClipboardManager(SecuritySettings())
                clip.copy(data["password"], label=data.get("title", "credential"))
                self._status.showMessage("Password copied to clipboard", 5000)
        except Exception as exc:
            logger.exception("Copy failed")
            self._status.showMessage(f"Copy failed: {exc}")

    def _on_settings(self) -> None:
        from securevault.ui.windows.settings_window import SettingsWindow
        dlg = SettingsWindow(self._container, parent=self)
        dlg.exec()

    def _on_context_menu(self, pos) -> None:
        row = self._table.rowAt(pos.y())
        if row < 0:
            return
        cred_id = self._table.item(row, 0).data(Qt.ItemDataRole.UserRole)

        menu = QMenu(self)
        copy_action = menu.addAction("Copy Password")
        edit_action = menu.addAction("Edit")
        delete_action = menu.addAction("Delete")
        action = menu.exec(self._table.mapToGlobal(pos))

        if action == copy_action:
            self._table.setCurrentRow(row)
            self._on_copy_password()
        elif action == edit_action:
            self._on_edit_credential(cred_id)
        elif action == delete_action:
            self._on_delete_credential(cred_id)

    def _on_edit_credential(self, cred_id: str) -> None:
        from securevault.ui.dialogs.edit_credential_dialog import EditCredentialDialog
        dlg = EditCredentialDialog(self._container, cred_id, parent=self)
        if dlg.exec():
            self._load_credentials()

    def _on_delete_credential(self, cred_id: str) -> None:
        reply = QMessageBox.question(
            self, "Delete Credential",
            "Are you sure you want to delete this credential?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )
        if reply == QMessageBox.StandardButton.Yes:
            try:
                from securevault.vault.credential_repository import CredentialRepository
                db = self._container.resolve("database_manager")
                CredentialRepository(db).delete(cred_id)
                self._load_credentials()
                self._status.showMessage("Credential deleted")
            except Exception as exc:
                self._status.showMessage(f"Delete failed: {exc}")

    def closeEvent(self, event) -> None:
        self._on_quit()
        event.accept()
