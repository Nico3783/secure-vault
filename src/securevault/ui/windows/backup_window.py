"""Backup window — create and restore vault backups."""

from __future__ import annotations

from pathlib import Path

from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QTableWidget, QTableWidgetItem, QHeaderView, QFileDialog,
    QMessageBox, QWidget, QAbstractItemView,
)
from PyQt6.QtCore import Qt

from securevault.core.dependency_container import DependencyContainer


class BackupWindow(QDialog):
    """Dialog for creating and restoring encrypted vault backups."""

    def __init__(self, container: DependencyContainer, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._container = container
        self.setWindowTitle("Backup & Restore")
        self.setMinimumSize(500, 400)
        self._build_ui()
        self._load_backups()

    def _build_ui(self) -> None:
        layout = QVBoxLayout(self)

        # Buttons
        btn_layout = QHBoxLayout()
        create_btn = QPushButton("Create Backup")
        create_btn.setStyleSheet(
            "QPushButton { background: #4A90D9; color: white; border-radius: 6px; "
            "padding: 8px 16px; font-weight: bold; } "
            "QPushButton:hover { background: #3A7BC8; }"
        )
        create_btn.clicked.connect(self._on_create_backup)
        btn_layout.addWidget(create_btn)

        restore_btn = QPushButton("Restore Selected")
        restore_btn.setStyleSheet(
            "QPushButton { background: #e67e22; color: white; border-radius: 6px; "
            "padding: 8px 16px; } "
            "QPushButton:hover { background: #d35400; }"
        )
        restore_btn.clicked.connect(self._on_restore)
        btn_layout.addWidget(restore_btn)
        btn_layout.addStretch()
        layout.addLayout(btn_layout)

        # Table
        self._table = QTableWidget()
        self._table.setColumnCount(2)
        self._table.setHorizontalHeaderLabels(["Filename", "Size"])
        self._table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        self._table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        layout.addWidget(self._table)

    def _load_backups(self) -> None:
        try:
            from securevault.vault.backup import BackupService
            from securevault.auth.session_manager import SessionManager
            from securevault.crypto.xchacha20.xchacha_service import XChaCha20Service
            from securevault.crypto.random.nonce_generator import NonceGenerator
            from securevault.config.settings import Settings
            from securevault.constants import CONFIG_FILE

            settings = Settings.load(CONFIG_FILE)
            session = self._container.resolve_or_none("session_manager") or SessionManager()
            xchacha = self._container.resolve("xchacha_service")
            db = self._container.resolve("database_manager")

            svc = BackupService(
                db=db, session=session, crypto=xchacha,
                nonce_gen=NonceGenerator(), settings=settings,
            )
            backups = svc.list_backups()

            self._table.setRowCount(len(backups))
            for i, bp in enumerate(backups):
                self._table.setItem(i, 0, QTableWidgetItem(bp.name))
                size = bp.stat().st_size if bp.exists() else 0
                self._table.setItem(i, 1, QTableWidgetItem(f"{size:,} bytes"))
                self._table.item(i, 0).setData(Qt.ItemDataRole.UserRole, str(bp))
        except Exception as exc:
            self._table.setRowCount(0)

    def _on_create_backup(self) -> None:
        try:
            from securevault.vault.backup import BackupService
            from securevault.auth.session_manager import SessionManager
            from securevault.crypto.xchacha20.xchacha_service import XChaCha20Service
            from securevault.crypto.random.nonce_generator import NonceGenerator
            from securevault.config.settings import Settings
            from securevault.constants import CONFIG_FILE

            settings = Settings.load(CONFIG_FILE)
            session = self._container.resolve_or_none("session_manager") or SessionManager()
            xchacha = self._container.resolve("xchacha_service")
            db = self._container.resolve("database_manager")

            svc = BackupService(
                db=db, session=session, crypto=xchacha,
                nonce_gen=NonceGenerator(), settings=settings,
            )
            path = svc.create_backup()
            QMessageBox.information(self, "Backup Created", f"Backup saved:\n{path.name}")
            self._load_backups()
        except Exception as exc:
            QMessageBox.warning(self, "Backup Failed", str(exc))

    def _on_restore(self) -> None:
        row = self._table.currentRow()
        if row < 0:
            QMessageBox.information(self, "No Selection", "Select a backup to restore.")
            return

        path_str = self._table.item(row, 0).data(Qt.ItemDataRole.UserRole)
        if not path_str:
            return

        reply = QMessageBox.warning(
            self, "Confirm Restore",
            "Restoring will overwrite your current vault. Continue?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )
        if reply != QMessageBox.StandardButton.Yes:
            return

        try:
            from securevault.vault.backup import BackupService
            from securevault.auth.session_manager import SessionManager
            from securevault.crypto.xchacha20.xchacha_service import XChaCha20Service
            from securevault.crypto.random.nonce_generator import NonceGenerator
            from securevault.config.settings import Settings
            from securevault.constants import CONFIG_FILE

            settings = Settings.load(CONFIG_FILE)
            session = self._container.resolve_or_none("session_manager") or SessionManager()
            xchacha = self._container.resolve("xchacha_service")
            db = self._container.resolve("database_manager")

            svc = BackupService(
                db=db, session=session, crypto=xchacha,
                nonce_gen=NonceGenerator(), settings=settings,
            )
            svc.restore_backup(Path(path_str))
            QMessageBox.information(self, "Restore Complete", "Vault restored successfully.")
        except Exception as exc:
            QMessageBox.warning(self, "Restore Failed", str(exc))
