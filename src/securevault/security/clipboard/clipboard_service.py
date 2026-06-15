"""Clipboard service — copy with auto-clear after timeout."""

from __future__ import annotations

import logging
import threading
from typing import Callable

logger = logging.getLogger(__name__)

try:
    from PyQt6.QtWidgets import QApplication
    from PyQt6.QtCore import QTimer

    _HAS_QT = True
except ImportError:
    _HAS_QT = False


class ClipboardService:
    """Copies text to the system clipboard and clears it after *clear_seconds*."""

    def __init__(self, clear_seconds: int = 30) -> None:
        self._clear_seconds = clear_seconds
        self._timer: threading.Timer | None = None
        self._on_clear_callback: Callable[[], None] | None = None

    def copy(self, text: str, label: str = "credential") -> None:
        """Copy *text* to the clipboard and schedule auto-clear."""
        if not _HAS_QT:
            logger.warning("PyQt6 not available — clipboard copy disabled")
            return

        clipboard = QApplication.clipboard()
        if clipboard is None:
            return

        clipboard.setText(text)
        logger.debug("Copied %s to clipboard (auto-clear in %ds)", label, self._clear_seconds)
        self._schedule_clear()

    def clear(self) -> None:
        """Immediately clear the clipboard."""
        if not _HAS_QT:
            return
        clipboard = QApplication.clipboard()
        if clipboard is not None:
            clipboard.clear()
            logger.debug("Clipboard cleared")
        if self._on_clear_callback:
            self._on_clear_callback()

    def set_on_clear(self, callback: Callable[[], None]) -> None:
        self._on_clear_callback = callback

    def _schedule_clear(self) -> None:
        if self._timer is not None:
            self._timer.cancel()
        self._timer = threading.Timer(self._clear_seconds, self.clear)
        self._timer.daemon = True
        self._timer.start()

    def shutdown(self) -> None:
        """Cancel pending timers and clear."""
        if self._timer is not None:
            self._timer.cancel()
            self._timer = None
        self.clear()
