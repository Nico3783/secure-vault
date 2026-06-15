"""Secure salt generation for key derivation."""

from __future__ import annotations

from securevault.crypto.random.csprng import CSPRNG
from securevault.constants import ARGON2_SALT_BYTES


class SaltGenerator:
    """Generates cryptographically random salts."""

    def __init__(self, _csprng: CSPRNG | None = None) -> None:
        self._rng = _csprng or CSPRNG()

    def argon2_salt(self, nbytes: int = ARGON2_SALT_BYTES) -> bytes:
        """Return a salt suitable for Argon2id."""
        if nbytes < 16:
            raise ValueError("Argon2id salt must be at least 16 bytes")
        return self._rng.token_bytes(nbytes)
