"""Cryptographically secure random number generation.

Uses Python's ``secrets`` module which is backed by the OS CSPRNG
(/dev/urandom on Linux, CryptGenRandom on Windows).
"""

from __future__ import annotations

import secrets
from typing import Union


class CSPRNG:
    """Cryptographically secure pseudo-random number generator."""

    @staticmethod
    def token_bytes(nbytes: int) -> bytes:
        """Return *nbytes* of random bytes."""
        if nbytes <= 0:
            raise ValueError("nbytes must be positive")
        return secrets.token_bytes(nbytes)

    @staticmethod
    def token_hex(nbytes: int) -> str:
        """Return *nbytes* of random bytes encoded as hex."""
        if nbytes <= 0:
            raise ValueError("nbytes must be positive")
        return secrets.token_hex(nbytes)

    @staticmethod
    def randbelow(upper: int) -> int:
        """Return a random int in [0, *upper*)."""
        if upper <= 0:
            raise ValueError("upper must be positive")
        return secrets.randbelow(upper)

    @staticmethod
    def choice(seq: Union[list, tuple, str]) -> object:
        """Return a random element from a non-empty sequence."""
        if not seq:
            raise ValueError("sequence must not be empty")
        return secrets.choice(seq)
