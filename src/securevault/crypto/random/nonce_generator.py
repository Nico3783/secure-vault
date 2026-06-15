"""Secure nonce generation for symmetric encryption."""

from __future__ import annotations

from securevault.crypto.random.csprng import CSPRNG
from securevault.constants import XCHACHA20_NONCE_BYTES, AES_GCM_NONCE_BYTES


class NonceGenerator:
    """Generates unique, random nonces for encryption algorithms."""

    def __init__(self, _csprng: CSPRNG | None = None) -> None:
        self._rng = _csprng or CSPRNG()

    def xchacha20_nonce(self) -> bytes:
        """Generate a 24-byte nonce for XChaCha20-Poly1305."""
        return self._rng.token_bytes(XCHACHA20_NONCE_BYTES)

    def aes_gcm_nonce(self) -> bytes:
        """Generate a 12-byte nonce for AES-256-GCM."""
        return self._rng.token_bytes(AES_GCM_NONCE_BYTES)
