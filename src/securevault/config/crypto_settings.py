"""Cryptographic configuration."""

from __future__ import annotations

from dataclasses import dataclass

from securevault.constants import (
    ARGON2_MEMORY_COST,
    ARGON2_TIME_COST,
    ARGON2_PARALLELISM,
    ARGON2_SALT_BYTES,
    ARGON2_KEY_LENGTH,
)


@dataclass
class CryptoSettings:
    """Argon2id and encryption parameters."""

    # Argon2id
    argon2_memory_cost: int = ARGON2_MEMORY_COST
    argon2_time_cost: int = ARGON2_TIME_COST
    argon2_parallelism: int = ARGON2_PARALLELISM
    argon2_salt_bytes: int = ARGON2_SALT_BYTES
    argon2_key_length: int = ARGON2_KEY_LENGTH

    # Algorithm selection
    preferred_algorithm: str = "xchacha20_poly1305"
