"""Memory cleaner — wipes sensitive data from memory on shutdown."""

from __future__ import annotations

import gc
import logging
from typing import Any

logger = logging.getLogger(__name__)

# Global registry of sensitive bytearrays to wipe
_SENSITIVE_BUFFERS: list[bytearray] = []


def register_sensitive(buffer: bytearray) -> None:
    """Register a bytearray for secure wiping on shutdown."""
    _SENSITIVE_BUFFERS.append(buffer)


class MemoryCleaner:
    """Wipes all registered sensitive data from process memory."""

    def wipe_all(self) -> int:
        """Zero out all registered buffers and force garbage collection.

        Returns:
            Number of buffers wiped.
        """
        count = 0
        for buf in _SENSITIVE_BUFFERS:
            try:
                for i in range(len(buf)):
                    buf[i] = 0
                count += 1
            except Exception:
                logger.exception("Failed to wipe buffer %d", count)

        _SENSITIVE_BUFFERS.clear()
        gc.collect()
        logger.debug("Wiped %d sensitive buffers from memory", count)
        return count

    def wipe_buffer(self, buf: bytearray) -> None:
        """Immediately zero out a single buffer."""
        try:
            for i in range(len(buf)):
                buf[i] = 0
        except Exception:
            logger.exception("Failed to wipe buffer")
