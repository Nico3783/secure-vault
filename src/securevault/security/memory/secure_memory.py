"""Secure memory utilities for handling sensitive data."""

from __future__ import annotations

import ctypes
import logging
import sys

logger = logging.getLogger(__name__)


def secure_zero(data: bytearray | bytes) -> None:
    """Overwrite *data* with zeros.

    For ``bytearray`` the overwrite happens in-place.
    For ``bytes`` a new zeroed ``bytearray`` is created (the original
    cannot be mutated).
    """
    if isinstance(data, bytes):
        buf = bytearray(data)
    else:
        buf = data

    for i in range(len(buf)):
        buf[i] = 0

    # Prevent compiler from optimising the zeroing away
    if sys.platform != "win32":
        try:
            ctypes.memset(id(buf) + bytearray.__basicsize__, 0, len(buf))
        except Exception:
            pass


def lock_memory(buf: bytearray | bytes) -> None:
    """Attempt to lock memory pages to prevent swapping to disk.

    This is a best-effort operation and may fail silently on some
    platforms.
    """
    if sys.platform == "linux":
        try:
            import mlock
            mlock.mlock(buf)
        except Exception:
            logger.debug("Could not lock memory (mlock unavailable)")


def unlock_memory(buf: bytearray | bytes) -> None:
    """Unlock previously locked memory pages."""
    if sys.platform == "linux":
        try:
            import mlock
            mlock.munlock(buf)
        except Exception:
            pass
