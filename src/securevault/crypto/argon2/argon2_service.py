"""Argon2id key derivation service.

Wraps ``argon2-cffi`` to derive encryption keys from user-supplied
passwords using memory-hard Argon2id.
"""

from __future__ import annotations

import json
import logging
from dataclasses import dataclass
from typing import Optional

from argon2.low_level import hash_secret_raw, Type

from securevault.constants import (
    ARGON2_MEMORY_COST,
    ARGON2_TIME_COST,
    ARGON2_PARALLELISM,
    ARGON2_SALT_BYTES,
    ARGON2_KEY_LENGTH,
)

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class Argon2Params:
    """Immutable record of Argon2id parameters used for a derivation."""

    memory_cost: int
    time_cost: int
    parallelism: int
    salt_bytes: int
    key_length: int

    def to_json(self) -> str:
        return json.dumps({
            "memory_cost": self.memory_cost,
            "time_cost": self.time_cost,
            "parallelism": self.parallelism,
            "salt_bytes": self.salt_bytes,
            "key_length": self.key_length,
        })

    @classmethod
    def from_json(cls, raw: str) -> "Argon2Params":
        d = json.loads(raw)
        return cls(**d)


class Argon2Service:
    """Derives keys from passwords using Argon2id."""

    def __init__(
        self,
        memory_cost: int = ARGON2_MEMORY_COST,
        time_cost: int = ARGON2_TIME_COST,
        parallelism: int = ARGON2_PARALLELISM,
        salt_bytes: int = ARGON2_SALT_BYTES,
        key_length: int = ARGON2_KEY_LENGTH,
    ) -> None:
        self._params = Argon2Params(
            memory_cost=memory_cost,
            time_cost=time_cost,
            parallelism=parallelism,
            salt_bytes=salt_bytes,
            key_length=key_length,
        )

    # Public API 
    def derive_key(
        self,
        password: str,
        salt: bytes,
        params: Optional[Argon2Params] = None,
    ) -> bytes:
        """Derive an encryption key from *password* and *salt*.

        Args:
            password: The user's master password (UTF-8 encoded internally).
            salt: Random salt of at least ``ARGON2_SALT_BYTES`` bytes.
            params: Override parameters (e.g. when verifying an old derivation).

        Returns:
            A ``key_length``-byte derived key.
        """
        p = params or self._params
        if len(salt) < 16:
            raise ValueError("Salt must be at least 16 bytes")
        if not password:
            raise ValueError("Password must not be empty")

        key = hash_secret_raw(
            secret=password.encode("utf-8"),
            salt=salt,
            time_cost=p.time_cost,
            memory_cost=p.memory_cost,
            parallelism=p.parallelism,
            hash_len=p.key_length,
            type=Type.ID,
        )
        logger.debug("Key derived (argon2id, %d bytes)", p.key_length)
        return key

    @property
    def params(self) -> Argon2Params:
        return self._params
