"""Main SecureVault UI — QApplication entry-point."""

from __future__ import annotations

import logging
from typing import Optional

from PyQt6.QtWidgets import QApplication, QWidget
from PyQt6.QtGui import QFont, QIcon, QPalette, QColor
from PyQt6.QtCore import Qt

from securevault.constants import APP_NAME, WINDOW_MIN_WIDTH, WINDOW_MIN_HEIGHT
from securevault.core.dependency_container import DependencyContainer

logger = logging.getLogger(__name__)


class SecureVaultUI(QApplication):
    """Top-level QApplication that owns the UI lifecycle."""

    def __init__(self, container: DependencyContainer) -> None:
        super().__init__([])
        self._container = container
        self._current_window: Optional["QWidget"] = None  # noqa: F821

        self.setApplicationName(APP_NAME)
        self.setOrganizationName(APP_NAME)
        self._apply_dark_theme()
        self._set_font()

    # Public API (called by SecureVaultApp.run) 
    def exec(self) -> int:  # noqa: A003
        """Show the login window and enter the Qt event loop."""
        self._show_login()
        return super().exec()

    def quit_app(self) -> None:
        """Cleanly exit the application."""
        self.quit()

    # Window transitions 
    def _show_login(self) -> None:
        from securevault.ui.windows.login_window import LoginWindow
        self._close_current()
        self._current_window = LoginWindow(
            container=self._container,
            on_success=self._show_dashboard,
        )
        self._current_window.show()

    def _show_dashboard(self) -> None:
        from securevault.ui.windows.dashboard_window import DashboardWindow
        self._close_current()
        self._current_window = DashboardWindow(
            container=self._container,
            on_logout=self._show_login,
            on_quit=self.quit_app,
        )
        self._current_window.show()

    def _close_current(self) -> None:
        if self._current_window is not None:
            self._current_window.close()
            self._current_window = None

    # Theming 
    def _apply_dark_theme(self) -> None:
        palette = QPalette()
        palette.setColor(QPalette.ColorRole.Window, QColor(30, 30, 30))
        palette.setColor(QPalette.ColorRole.WindowText, QColor(220, 220, 220))
        palette.setColor(QPalette.ColorRole.Base, QColor(35, 35, 35))
        palette.setColor(QPalette.ColorRole.AlternateBase, QColor(45, 45, 45))
        palette.setColor(QPalette.ColorRole.ToolTipBase, QColor(50, 50, 50))
        palette.setColor(QPalette.ColorRole.ToolTipText, QColor(220, 220, 220))
        palette.setColor(QPalette.ColorRole.Text, QColor(220, 220, 220))
        palette.setColor(QPalette.ColorRole.Button, QColor(45, 45, 45))
        palette.setColor(QPalette.ColorRole.ButtonText, QColor(220, 220, 220))
        palette.setColor(QPalette.ColorRole.BrightText, QColor(255, 50, 50))
        palette.setColor(QPalette.ColorRole.Link, QColor(74, 144, 217))
        palette.setColor(QPalette.ColorRole.Highlight, QColor(74, 144, 217))
        palette.setColor(QPalette.ColorRole.HighlightedText, QColor(255, 255, 255))
        self.setPalette(palette)

    def _set_font(self) -> None:
        font = QFont("Segoe UI", 10)
        font.setStyleStrategy(QFont.StyleStrategy.PreferAntialias)
        self.setFont(font)
