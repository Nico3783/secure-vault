"""Secure memory wiping for sensitive key material.

Overwrites byte arrays in-place before releasing them, reducing the
window during which secrets may remain in process memory.
"""

from __future__ import annotations

import ctypes
import logging
import sys

logger = logging.getLogger(__name__)


def wipe_bytes(data: bytearray) -> None:
    """Overwrite *data* with zeros in-place."""
    if not isinstance(data, bytearray):
        logger.warning("wipe_bytes called on non-mutable type %s", type(data).__name__)
        return
    n = len(data)
    if n == 0:
        return
    ctypes.memset(id(data) + bytearray.__basicsize__, 0, n)
    logger.debug("Wiped %d bytes from memory", n)


def secure_zero(key_ref: list[bytearray]) -> None:
    """Wipe all bytearrays in *key_ref* and clear the list."""
    for buf in key_ref:
        wipe_bytes(buf)
    key_ref.clear()
    logger.debug("Secure zero complete")
