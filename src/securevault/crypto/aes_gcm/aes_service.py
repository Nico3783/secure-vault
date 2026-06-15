"""AES-256-GCM authenticated encryption service.

Secondary encryption algorithm for SecureVault.  Used for compatibility
and backup encryption where XChaCha20-Poly1305 is not available.
"""

from __future__ import annotations

import logging

from cryptography.hazmat.primitives.ciphers.aead import AESGCM

from securevault.constants import AES_GCM_KEY_BYTES, AES_GCM_NONCE_BYTES

logger = logging.getLogger(__name__)


class AesGcmService:
    """Encrypt and decrypt using AES-256-GCM."""

    @staticmethod
    def encrypt(key: bytes, plaintext: bytes, nonce: bytes, aad: bytes | None = None) -> bytes:
        """Encrypt *plaintext* and return ``nonce || ciphertext || tag``."""
        if len(key) != AES_GCM_KEY_BYTES:
            raise ValueError(f"Key must be {AES_GCM_KEY_BYTES} bytes")
        if len(nonce) != AES_GCM_NONCE_BYTES:
            raise ValueError(f"Nonce must be {AES_GCM_NONCE_BYTES} bytes")

        cipher = AESGCM(key)
        ciphertext = cipher.encrypt(nonce, plaintext, aad)
        logger.debug("AES-256-GCM encrypted %d bytes", len(plaintext))
        return nonce + ciphertext

    @staticmethod
    def decrypt(key: bytes, data: bytes, aad: bytes | None = None) -> bytes:
        """Decrypt ``nonce || ciphertext || tag`` and return plaintext."""
        if len(key) != AES_GCM_KEY_BYTES:
            raise ValueError(f"Key must be {AES_GCM_KEY_BYTES} bytes")
        if len(data) < AES_GCM_NONCE_BYTES + 16:
            raise ValueError("Data too short — must contain nonce + tag + ciphertext")

        nonce = data[:AES_GCM_NONCE_BYTES]
        ciphertext = data[AES_GCM_NONCE_BYTES:]

        cipher = AESGCM(key)
        plaintext = cipher.decrypt(nonce, ciphertext, aad)
        logger.debug("AES-256-GCM decrypted %d bytes", len(plaintext))
        return plaintext
