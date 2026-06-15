"""Clipboard manager with secure auto-clear.

Copies sensitive values to the system clipboard and automatically clears
them after a configurable timeout.
"""

from __future__ import annotations

import logging
import threading
import time

from securevault.config.security_settings import SecuritySettings

logger = logging.getLogger(__name__)

try:
    import PyQt6.QtWidgets as QtWidgets
    _CLIPBOARD_AVAILABLE = True
except ImportError:
    _CLIPBOARD_AVAILABLE = False


class ClipboardManager:
    """Manages clipboard copy/paste with automatic clearing."""

    def __init__(self, settings: SecuritySettings) -> None:
        self._timeout = settings.clipboard_clear_seconds
        self._clear_timer: threading.Timer | None = None

    def copy(self, text: str, label: str = "password") -> None:
        """Copy *text* to clipboard and schedule auto-clear."""
        if not _CLIPBOARD_AVAILABLE:
            logger.warning("PyQt6 not available — clipboard copy skipped")
            return

        app = QtWidgets.QApplication.instance()
        if app is None:
            logger.warning("No QApplication instance — clipboard copy skipped")
            return

        clipboard = app.clipboard()
        clipboard.setText(text)
        logger.info("Copied %s to clipboard (auto-clear in %ds)", label, self._timeout)
        self._schedule_clear()

    def clear(self) -> None:
        """Immediately clear the clipboard."""
        if not _CLIPBOARD_AVAILABLE:
            return
        app = QtWidgets.QApplication.instance()
        if app is not None:
            app.clipboard().clear()
            logger.info("Clipboard cleared")

    def _schedule_clear(self) -> None:
        if self._clear_timer is not None:
            self._clear_timer.cancel()
        self._clear_timer = threading.Timer(self._timeout, self.clear)
        self._clear_timer.daemon = True
        self._clear_timer.start()
