"""Clipboard wiper — aggressively clears clipboard contents."""

from __future__ import annotations

import logging

logger = logging.getLogger(__name__)

try:
    from PyQt6.QtWidgets import QApplication

    _HAS_QT = True
except ImportError:
    _HAS_QT = False


class ClipboardWiper:
    """Force-clears the system clipboard multiple times to ensure data is gone."""

    def __init__(self, passes: int = 3) -> None:
        self._passes = passes

    def wipe(self) -> None:
        """Overwrite and clear the clipboard multiple times."""
        if not _HAS_QT:
            return

        clipboard = QApplication.clipboard()
        if clipboard is None:
            return

        for i in range(self._passes):
            clipboard.setText("")
            clipboard.clear()

        logger.debug("Clipboard wiped (%d passes)", self._passes)
