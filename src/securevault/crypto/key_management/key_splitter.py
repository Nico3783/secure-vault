"""Key splitting for dual-key model.

Implements a simple XOR-based key split so that the vault encryption key
(KEK) and the data encryption key (DEK) can be managed independently.
"""

from __future__ import annotations

import logging

from securevault.crypto.random.csprng import CSPRNG

logger = logging.getLogger(__name__)


class KeySplitter:
    """Splits and combines keys for the two-key model."""

    def __init__(self) -> None:
        self._rng = CSPRNG()

    def split(self, key: bytes) -> tuple[bytes, bytes]:
        """Split *key* into two shares: ``share_a XOR share_b = key``."""
        share_a = self._rng.token_bytes(len(key))
        share_b = bytes(a ^ b for a, b in zip(key, share_a))
        return share_a, share_b

    @staticmethod
    def combine(share_a: bytes, share_b: bytes) -> bytes:
        """Combine two shares to recover the original key."""
        if len(share_a) != len(share_b):
            raise ValueError("Shares must have equal length")
        return bytes(a ^ b for a, b in zip(share_a, share_b))
