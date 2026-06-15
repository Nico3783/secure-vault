"""Security status widget — shows vault lock status and session info."""

from __future__ import annotations

from PyQt6.QtWidgets import QWidget, QHBoxLayout, QLabel
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QFont


class SecurityStatusWidget(QWidget):
    """Compact status indicator showing vault lock state and session timer."""

    def __init__(self, parent=None) -> None:
        super().__init__(parent)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(8, 4, 8, 4)

        self._lock_icon = QLabel("\U0001f513")
        self._lock_icon.setFont(QFont("Segoe UI Emoji", 14))
        layout.addWidget(self._lock_icon)

        self._status_label = QLabel("Locked")
        self._status_label.setStyleSheet("color: #e74c3c; font-weight: bold; font-size: 11px;")
        layout.addWidget(self._status_label)

        self._timer_label = QLabel("")
        self._timer_label.setStyleSheet("color: #888; font-size: 10px;")
        layout.addWidget(self._timer_label)

        layout.addStretch()

        self._poll = QTimer(self)
        self._poll.setInterval(5000)
        self._poll.timeout.connect(self._refresh)
        self._poll.start()

    def set_unlocked(self, remaining_seconds: int = 0) -> None:
        self._lock_icon.setText("\U0001f512")
        self._status_label.setText("Unlocked")
        self._status_label.setStyleSheet("color: #2ecc71; font-weight: bold; font-size: 11px;")
        if remaining_seconds > 0:
            mins, secs = divmod(remaining_seconds, 60)
            self._timer_label.setText(f"Session: {mins:02d}:{secs:02d}")
        else:
            self._timer_label.setText("")

    def set_locked(self) -> None:
        self._lock_icon.setText("\U0001f513")
        self._status_label.setText("Locked")
        self._status_label.setStyleSheet("color: #e74c3c; font-weight: bold; font-size: 11px;")
        self._timer_label.setText("")

    def _refresh(self) -> None:
        # Placeholder — would query SessionManager for remaining time
        pass
