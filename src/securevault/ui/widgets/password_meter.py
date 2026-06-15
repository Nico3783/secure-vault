"""Password strength meter widget — visual bar indicating password quality."""

from __future__ import annotations

from PyQt6.QtWidgets import QWidget, QHBoxLayout, QLabel, QFrame
from PyQt6.QtCore import Qt, QSize
from PyQt6.QtGui import QColor, QPainter


class PasswordMeter(QWidget):
    """Visual password strength indicator bar."""

    STRENGTH_COLORS = {
        "very_weak": QColor(231, 76, 60),
        "weak": QColor(230, 126, 34),
        "fair": QColor(241, 196, 15),
        "strong": QColor(46, 204, 113),
        "very_strong": QColor(39, 174, 96),
    }

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setMinimumHeight(8)
        self.setMaximumHeight(12)
        self._level = "very_weak"
        self._score = 0

    def set_strength(self, score: int, label: str = "") -> None:
        """Update the bar. Score 0-100, label from StrengthChecker."""
        self._score = max(0, min(100, score))
        if score < 20:
            self._level = "very_weak"
        elif score < 40:
            self._level = "weak"
        elif score < 60:
            self._level = "fair"
        elif score < 80:
            self._level = "strong"
        else:
            self._level = "very_strong"
        self.update()

    def paintEvent(self, event) -> None:  # noqa: N802
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        # Background
        painter.setBrush(QColor(50, 50, 50))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawRoundedRect(0, 0, self.width(), self.height(), 4, 4)

        # Filled portion
        color = self.STRENGTH_COLORS.get(self._level, QColor(231, 76, 60))
        fill_width = int(self.width() * self._score / 100)
        painter.setBrush(color)
        painter.drawRoundedRect(0, 0, fill_width, self.height(), 4, 4)

        painter.end()
