"""Credential table widget — reusable table for displaying credentials."""

from __future__ import annotations

from PyQt6.QtWidgets import (
    QTableWidget, QTableWidgetItem, QHeaderView, QAbstractItemView,
)
from PyQt6.QtCore import Qt, pyqtSignal


class CredentialTable(QTableWidget):
    """Reusable table widget for credential lists."""

    credential_activated = pyqtSignal(str)  # emits credential_id on double-click

    HEADERS = ["Title", "Username", "URL", "Category", "Updated"]

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setColumnCount(len(self.HEADERS))
        self.setHorizontalHeaderLabels(self.HEADERS)
        self.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        for col in range(1, len(self.HEADERS)):
            self.horizontalHeader().setSectionResizeMode(col, QHeaderView.ResizeMode.ResizeToContents)
        self.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.doubleClicked.connect(self._on_double_click)

    def set_credentials(self, credentials: list[dict]) -> None:
        """Populate the table from a list of credential dicts."""
        self.setRowCount(len(credentials))
        for i, c in enumerate(credentials):
            self.setItem(i, 0, QTableWidgetItem(c.get("title", "")))
            self.setItem(i, 1, QTableWidgetItem(c.get("username", "")))
            self.setItem(i, 2, QTableWidgetItem(c.get("url", "")))
            self.setItem(i, 3, QTableWidgetItem(c.get("category_id", "")))
            updated = c.get("updated_at", "")
            if hasattr(updated, "strftime"):
                updated = updated.strftime("%Y-%m-%d %H:%M")
            self.setItem(i, 4, QTableWidgetItem(str(updated)))
            # Store credential ID
            self.item(i, 0).setData(Qt.ItemDataRole.UserRole, c.get("id", ""))

    def get_selected_id(self) -> str | None:
        row = self.currentRow()
        if row < 0:
            return None
        item = self.item(row, 0)
        return item.data(Qt.ItemDataRole.UserRole) if item else None

    def _on_double_click(self) -> None:
        cred_id = self.get_selected_id()
        if cred_id:
            self.credential_activated.emit(cred_id)
