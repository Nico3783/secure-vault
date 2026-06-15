"""Abstract cryptographic interface.

Defines the contract that all encryption service implementations must
follow, ensuring the UI and vault layers remain algorithm-agnostic.
"""

from __future__ import annotations

from abc import ABC, abstractmethod


class CryptoInterface(ABC):
    """Abstract base for authenticated encryption services."""

    @abstractmethod
    def encrypt(self, key: bytes, plaintext: bytes, nonce: bytes, aad: bytes | None = None) -> bytes:
        """Encrypt *plaintext* and return ``nonce || ciphertext || tag``."""

    @abstractmethod
    def decrypt(self, key: bytes, data: bytes, aad: bytes | None = None) -> bytes:
        """Decrypt ``nonce || ciphertext || tag`` and return plaintext."""
