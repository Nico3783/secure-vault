"""Settings window — preferences dialog."""

from __future__ import annotations

from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QSpinBox,
    QPushButton, QComboBox, QGroupBox, QFormLayout, QWidget,
)
from PyQt6.QtCore import Qt

from securevault.core.dependency_container import DependencyContainer


class SettingsWindow(QDialog):
    """Application settings dialog."""

    def __init__(self, container: DependencyContainer, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._container = container
        self.setWindowTitle("Settings")
        self.setMinimumWidth(420)
        self._build_ui()

    def _build_ui(self) -> None:
        layout = QVBoxLayout(self)

        # Security settings
        sec_group = QGroupBox("Security")
        sec_layout = QFormLayout()

        self._auto_lock = QSpinBox()
        self._auto_lock.setRange(1, 60)
        self._auto_lock.setValue(5)
        self._auto_lock.setSuffix(" minutes")
        sec_layout.addRow("Auto-lock timeout:", self._auto_lock)

        self._clipboard_clear = QSpinBox()
        self._clipboard_clear.setRange(5, 120)
        self._clipboard_clear.setValue(30)
        self._clipboard_clear.setSuffix(" seconds")
        sec_layout.addRow("Clipboard clear:", self._clipboard_clear)

        sec_group.setLayout(sec_layout)
        layout.addWidget(sec_group)

        # Appearance
        app_group = QGroupBox("Appearance")
        app_layout = QFormLayout()

        self._theme = QComboBox()
        self._theme.addItems(["dark", "light"])
        app_layout.addRow("Theme:", self._theme)

        app_group.setLayout(app_layout)
        layout.addWidget(app_group)

        layout.addStretch()

        # Buttons
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        cancel_btn = QPushButton("Cancel")
        cancel_btn.clicked.connect(self.reject)
        btn_layout.addWidget(cancel_btn)

        save_btn = QPushButton("Save")
        save_btn.setStyleSheet(
            "QPushButton { background: #4A90D9; color: white; border-radius: 6px; "
            "padding: 6px 20px; font-weight: bold; } "
            "QPushButton:hover { background: #3A7BC8; }"
        )
        save_btn.clicked.connect(self._on_save)
        btn_layout.addWidget(save_btn)
        layout.addLayout(btn_layout)

    def _on_save(self) -> None:
        try:
            from securevault.config.settings import Settings
            settings = Settings.load(
                __import__("securevault.constants", fromlist=["CONFIG_FILE"]).CONFIG_FILE
            )
            settings.ui.theme = self._theme.currentText()
            settings.security.auto_lock_minutes = self._auto_lock.value()
            settings.security.clipboard_clear_seconds = self._clipboard_clear.value()
            from securevault.constants import CONFIG_FILE
            settings.save(CONFIG_FILE)
        except Exception:
            pass
        self.accept()
