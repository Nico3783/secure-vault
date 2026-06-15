"""AES-256-GCM parameter validation."""

from __future__ import annotations

import logging

logger = logging.getLogger(__name__)


class AesValidator:
    """Validates AES-256-GCM parameters."""

    @staticmethod
    def validate_key(key: bytes) -> bool:
        if len(key) != 32:
            logger.warning("AES key must be 32 bytes, got %d", len(key))
            return False
        return True

    @staticmethod
    def validate_nonce(nonce: bytes) -> bool:
        if len(nonce) != 12:
            logger.warning("AES nonce must be 12 bytes, got %d", len(nonce))
            return False
        return True

    @staticmethod
    def validate_ciphertext(data: bytes) -> bool:
        min_size = 12 + 16  # nonce + tag
        if len(data) < min_size:
            logger.warning("AES ciphertext too short: %d bytes", len(data))
            return False
        return True
