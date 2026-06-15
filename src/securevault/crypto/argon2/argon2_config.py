"""Argon2id configuration constants and parameter loader."""

from __future__ import annotations

from dataclasses import dataclass

from securevault.constants import (
    ARGON2_MEMORY_COST,
    ARGON2_TIME_COST,
    ARGON2_PARALLELISM,
    ARGON2_SALT_BYTES,
    ARGON2_KEY_LENGTH,
)


@dataclass(frozen=True)
class Argon2Config:
    """Immutable Argon2id configuration."""

    memory_cost: int = ARGON2_MEMORY_COST
    time_cost: int = ARGON2_TIME_COST
    parallelism: int = ARGON2_PARALLELISM
    salt_bytes: int = ARGON2_SALT_BYTES
    key_length: int = ARGON2_KEY_LENGTH
