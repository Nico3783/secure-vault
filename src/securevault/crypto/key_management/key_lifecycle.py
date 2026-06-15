"""Key lifecycle management.

Manages the creation, rotation, and retirement of encryption keys.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass, field
from datetime import datetime, timezone

from securevault.crypto.random.csprng import CSPRNG
from securevault.constants import XCHACHA20_KEY_BYTES

logger = logging.getLogger(__name__)


@dataclass
class ManagedKey:
    """Metadata about an encryption key."""

    key_id: bytes
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    retired: bool = False
    purpose: str = "encryption"


class KeyLifecycle:
    """Tracks the lifecycle of encryption keys."""

    def __init__(self) -> None:
        self._rng = CSPRNG()
        self._keys: dict[bytes, ManagedKey] = {}

    def generate_key(self, purpose: str = "encryption") -> tuple[bytes, ManagedKey]:
        """Generate a new random key and register it."""
        key_material = self._rng.token_bytes(XCHACHA20_KEY_BYTES)
        key_id = self._rng.token_bytes(8)
        meta = ManagedKey(key_id=key_id, purpose=purpose)
        self._keys[key_id] = meta
        logger.info("Generated key %s for '%s'", key_id.hex()[:8], purpose)
        return key_material, meta

    def retire_key(self, key_id: bytes) -> None:
        if key_id in self._keys:
            self._keys[key_id].retired = True
            logger.info("Retired key %s", key_id.hex()[:8])

    def is_active(self, key_id: bytes) -> bool:
        meta = self._keys.get(key_id)
        return meta is not None and not meta.retired
