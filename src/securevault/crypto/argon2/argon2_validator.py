"""Argon2id parameter validation."""

from __future__ import annotations

import logging

from securevault.config.crypto_settings import CryptoSettings

logger = logging.getLogger(__name__)

# Hard lower bounds (security policy)
MIN_MEMORY_COST = 32768   # 32 MB
MIN_TIME_COST = 2
MIN_PARALLELISM = 1
MIN_SALT_BYTES = 16
MIN_KEY_LENGTH = 16


class Argon2Validator:
    """Validates Argon2id parameters against security policy."""

    @staticmethod
    def validate_params(
        memory_cost: int,
        time_cost: int,
        parallelism: int,
        salt_bytes: int,
        key_length: int,
    ) -> list[str]:
        """Return a list of violation strings (empty = valid)."""
        violations: list[str] = []
        if memory_cost < MIN_MEMORY_COST:
            violations.append(f"memory_cost {memory_cost} < minimum {MIN_MEMORY_COST}")
        if time_cost < MIN_TIME_COST:
            violations.append(f"time_cost {time_cost} < minimum {MIN_TIME_COST}")
        if parallelism < MIN_PARALLELISM:
            violations.append(f"parallelism {parallelism} < minimum {MIN_PARALLELISM}")
        if salt_bytes < MIN_SALT_BYTES:
            violations.append(f"salt_bytes {salt_bytes} < minimum {MIN_SALT_BYTES}")
        if key_length < MIN_KEY_LENGTH:
            violations.append(f"key_length {key_length} < minimum {MIN_KEY_LENGTH}")
        return violations

    @classmethod
    def validate_settings(cls, settings: CryptoSettings) -> bool:
        """Validate settings and log any violations. Returns True if valid."""
        violations = cls.validate_params(
            settings.argon2_memory_cost,
            settings.argon2_time_cost,
            settings.argon2_parallelism,
            settings.argon2_salt_bytes,
            settings.argon2_key_length,
        )
        if violations:
            for v in violations:
                logger.warning("Argon2id parameter violation: %s", v)
            return False
        return True
