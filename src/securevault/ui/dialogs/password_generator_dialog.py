"""Password generator dialog — generate and copy strong passwords."""

from __future__ import annotations

from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QPushButton, QSlider, QCheckBox, QWidget, QFormLayout,
    QMessageBox,
)
from PyQt6.QtCore import Qt

from securevault.core.dependency_container import DependencyContainer


class PasswordGeneratorDialog(QDialog):
    """Dialog for generating random passwords."""

    def __init__(self, container: DependencyContainer, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._container = container
        self.setWindowTitle("Password Generator")
        self.setMinimumWidth(420)
        self._build_ui()
        self._generate()

    def _build_ui(self) -> None:
        layout = QVBoxLayout(self)

        form = QFormLayout()

        # Length slider
        self._length_slider = QSlider(Qt.Orientation.Horizontal)
        self._length_slider.setRange(8, 64)
        self._length_slider.setValue(20)
        self._length_slider.setTickPosition(QSlider.TickPosition.TicksBelow)
        self._length_slider.setTickInterval(4)
        self._length_slider.valueChanged.connect(self._on_length_changed)

        self._length_label = QLabel("20")
        self._length_label.setFixedWidth(30)
        length_row = QHBoxLayout()
        length_row.addWidget(self._length_slider)
        length_row.addWidget(self._length_label)
        length_container = QWidget()
        length_container.setLayout(length_row)
        form.addRow("Length:", length_container)

        self._uppercase = QCheckBox("Uppercase (A-Z)")
        self._uppercase.setChecked(True)
        form.addRow("", self._uppercase)

        self._lowercase = QCheckBox("Lowercase (a-z)")
        self._lowercase.setChecked(True)
        form.addRow("", self._lowercase)

        self._digits = QCheckBox("Digits (0-9)")
        self._digits.setChecked(True)
        form.addRow("", self._digits)

        self._symbols = QCheckBox("Symbols (!@#$...)")
        self._symbols.setChecked(True)
        form.addRow("", self._symbols)

        layout.addLayout(form)

        # Generated password
        self._output = QLineEdit()
        self._output.setReadOnly(True)
        self._output.setStyleSheet(
            "QLineEdit { font-family: Consolas, monospace; font-size: 14px; "
            "padding: 10px; background: #1a1a1a; color: #4A90D9; border: 1px solid #444; }"
        )
        layout.addWidget(self._output)

        # Buttons
        btn_layout = QHBoxLayout()
        gen_btn = QPushButton("Regenerate")
        gen_btn.setStyleSheet(
            "QPushButton { background: #555; color: #ddd; border-radius: 6px; padding: 6px 14px; } "
            "QPushButton:hover { background: #666; }"
        )
        gen_btn.clicked.connect(self._generate)
        btn_layout.addWidget(gen_btn)

        copy_btn = QPushButton("Copy to Clipboard")
        copy_btn.setStyleSheet(
            "QPushButton { background: #4A90D9; color: white; border-radius: 6px; "
            "padding: 6px 14px; font-weight: bold; } "
            "QPushButton:hover { background: #3A7BC8; }"
        )
        copy_btn.clicked.connect(self._on_copy)
        btn_layout.addWidget(copy_btn)
        btn_layout.addStretch()

        close_btn = QPushButton("Close")
        close_btn.clicked.connect(self.accept)
        btn_layout.addWidget(close_btn)
        layout.addLayout(btn_layout)

    def _on_length_changed(self, val: int) -> None:
        self._length_label.setText(str(val))

    def _generate(self) -> None:
        try:
            from securevault.tools.password_generator import PasswordGenerator
            gen = PasswordGenerator()
            pw = gen.generate(length=self._length_slider.value())
            self._output.setText(pw)
        except Exception:
            import secrets
            import string
            chars = ""
            if self._uppercase.isChecked():
                chars += string.ascii_uppercase
            if self._lowercase.isChecked():
                chars += string.ascii_lowercase
            if self._digits.isChecked():
                chars += string.digits
            if self._symbols.isChecked():
                chars += "!@#$%^&*()-_=+[]{}|;:,.<>?"
            if not chars:
                chars = string.ascii_letters + string.digits
            pw = ''.join(secrets.choice(chars) for _ in range(self._length_slider.value()))
            self._output.setText(pw)

    def _on_copy(self) -> None:
        pw = self._output.text()
        if pw:
            try:
                from securevault.ui.clipboard_manager import ClipboardManager
                from securevault.config.security_settings import SecuritySettings
                clip = ClipboardManager(SecuritySettings())
                clip.copy(pw, label="generated password")
            except Exception:
                pass
