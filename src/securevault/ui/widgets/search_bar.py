"""Search bar widget — text input with clear button and debounced search."""

from __future__ import annotations

from PyQt6.QtWidgets import (
    QWidget, QHBoxLayout, QLineEdit, QPushButton, QLabel,
)
from PyQt6.QtCore import Qt, QTimer, pyqtSignal


class SearchBar(QWidget):
    """Debounced search input with a clear button."""

    search_changed = pyqtSignal(str)

    def __init__(self, placeholder: str = "Search...", debounce_ms: int = 300, parent=None) -> None:
        super().__init__(parent)
        self._debounce_ms = debounce_ms

        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        self._input = QLineEdit()
        self._input.setPlaceholderText(placeholder)
        self._input.setMinimumHeight(34)
        self._input.setStyleSheet(
            "QLineEdit { border: 1px solid #555; border-radius: 6px; "
            "padding: 6px 10px; background: #2a2a2a; color: #ddd; }"
        )
        layout.addWidget(self._input, stretch=1)

        self._clear_btn = QPushButton("x")
        self._clear_btn.setFixedSize(24, 24)
        self._clear_btn.setStyleSheet(
            "QPushButton { background: transparent; color: #888; border: none; font-weight: bold; } "
            "QPushButton:hover { color: #ddd; }"
        )
        self._clear_btn.clicked.connect(self._clear)
        layout.addWidget(self._clear_btn)

        self._timer = QTimer(self)
        self._timer.setSingleShot(True)
        self._timer.setInterval(self._debounce_ms)
        self._timer.timeout.connect(self._emit_search)

        self._input.textChanged.connect(lambda: self._timer.start())

    def text(self) -> str:
        return self._input.text().strip()

    def _clear(self) -> None:
        self._input.clear()
        self.search_changed.emit("")

    def _emit_search(self) -> None:
        self.search_changed.emit(self.text())
