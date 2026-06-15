"""Key derivation service.

Derives separate keys for different purposes from a single master key
using HKDF.
"""

from __future__ import annotations

import logging

from cryptography.hazmat.primitives.hashes import SHA256
from cryptography.hazmat.primitives.kdf.hkdf import HKDF

logger = logging.getLogger(__name__)


class KeyDerivation:
    """Derives purpose-specific keys from a master key using HKDF-SHA256."""

    @staticmethod
    def derive(
        master_key: bytes,
        info: bytes,
        length: int = 32,
    ) -> bytes:
        """Derive a key of *length* bytes from *master_key*.

        Args:
            master_key: The root key material.
            info: Context/application-specific string.
            length: Desired output length in bytes.
        """
        hkdf = HKDF(
            algorithm=SHA256(),
            length=length,
            salt=None,
            info=info,
        )
        derived = hkdf.derive(master_key)
        logger.debug("Derived %d-byte key for '%s'", length, info.decode("utf-8", errors="replace"))
        return derived
