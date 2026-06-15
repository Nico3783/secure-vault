"""Secure token generation for API keys, recovery tokens, etc."""

from __future__ import annotations

import secrets

from securevault.constants import TOKEN_BYTES


class TokenGenerator:
    """Generates URL-safe, cryptographically random tokens."""

    @staticmethod
    def generate(nbytes: int = TOKEN_BYTES) -> str:
        """Return a URL-safe Base64-encoded token."""
        if nbytes <= 0:
            raise ValueError("nbytes must be positive")
        return secrets.token_urlsafe(nbytes)

    @staticmethod
    def generate_hex(nbytes: int = TOKEN_BYTES) -> str:
        """Return a hex-encoded token."""
        if nbytes <= 0:
            raise ValueError("nbytes must be positive")
        return secrets.token_hex(nbytes)
