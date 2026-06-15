"""Authentication tag validation for XChaCha20-Poly1305.

Tag validation is handled implicitly by the ``cryptography`` library's
``decrypt()`` method which raises ``InvalidTag`` on tampered ciphertext.
This module provides explicit helpers for pre-decryption checks.
"""

from __future__ import annotations

import logging

logger = logging.getLogger(__name__)

# Poly1305 tag is always 16 bytes
TAG_SIZE = 16


class TagValidator:
    """Utilities for verifying ciphertext integrity before decryption."""

    @staticmethod
    def has_valid_tag_length(data: bytes, nonce_size: int = 24) -> bool:
        """Check that *data* contains at least nonce + tag."""
        min_size = nonce_size + TAG_SIZE
        valid = len(data) >= min_size
        if not valid:
            logger.warning(
                "Ciphertext too short: %d bytes (need at least %d)", len(data), min_size
            )
        return valid

    @staticmethod
    def extract_tag(data: bytes, nonce_size: int = 24) -> bytes | None:
        """Return the last 16 bytes (the Poly1305 tag) or *None*."""
        if not TagValidator.has_valid_tag_length(data, nonce_size):
            return None
        return data[-TAG_SIZE:]
