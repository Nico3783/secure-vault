"""Nonce management for XChaCha20-Poly1305.

Ensures nonce uniqueness per key by maintaining a counter-based approach
alongside random generation.
"""

from __future__ import annotations

import logging
import struct

from securevault.crypto.random.csprng import CSPRNG
from securevault.constants import XCHACHA20_NONCE_BYTES

logger = logging.getLogger(__name__)


class NonceManager:
    """Generates and tracks nonces for XChaCha20-Poly1305.

    Strategy: 8-byte random prefix + 8-byte big-endian counter.
    This provides 2^64 unique nonces per key while keeping the full
    24-byte nonce size.
    """

    def __init__(self) -> None:
        self._rng = CSPRNG()
        self._counters: dict[bytes, int] = {}

    def generate(self, key_id: bytes | None = None) -> bytes:
        """Return a unique 24-byte nonce.

        If *key_id* is provided, uses the counter-based approach.
        Otherwise falls back to fully random nonces.
        """
        if key_id is None:
            return self._rng.token_bytes(XCHACHA20_NONCE_BYTES)

        counter = self._counters.get(key_id, 0)
        if counter >= 2**64:
            raise RuntimeError(f"Nonce space exhausted for key {key_id.hex()[:8]}…")

        prefix = self._rng.token_bytes(8)
        nonce = prefix + struct.pack(">Q", counter)
        self._counters[key_id] = counter + 1
        return nonce

    def reset_counter(self, key_id: bytes) -> None:
        """Reset the counter for a given key (e.g. after key rotation)."""
        self._counters.pop(key_id, None)
