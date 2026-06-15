"""Master password service.

Handles the complete lifecycle of the master password: initial creation,
verification, and rotation.  Stores only a Argon2id hash of the master
password in the database — never the plaintext.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Optional

from securevault.crypto.argon2.argon2_service import Argon2Service
from securevault.crypto.random.salt_generator import SaltGenerator
from securevault.crypto.key_management.memory_wiping import secure_zero
from securevault.database.connection import DatabaseManager

logger = logging.getLogger(__name__)


@dataclass
class MasterPasswordMeta:
    """Metadata stored alongside the master password hash."""

    salt: bytes
    argon2_params_json: str
    created_at: datetime
    version: int = 1


class MasterPasswordService:
    """Manages the master password vault lock."""

    def __init__(
        self,
        db: DatabaseManager,
        argon2: Argon2Service,
        salt_gen: SaltGenerator | None = None,
    ) -> None:
        self._db = db
        self._argon2 = argon2
        self._salt_gen = salt_gen or SaltGenerator()

    # Public API 
    def is_set(self) -> bool:
        """Return True if a master password has been initialised."""
        row = self._db.execute_fetchone(
            "SELECT id FROM master_password LIMIT 1"
        )
        return row is not None

    def create(self, password: str) -> None:
        """Create the initial master password hash.

        Raises ``ValueError`` if a master password already exists.
        """
        if self.is_set():
            raise ValueError("Master password already exists — use rotate() instead")

        salt = self._salt_gen.argon2_salt()
        key = self._argon2.derive_key(password, salt)
        params_json = self._argon2.params.to_json()

        now = datetime.now(timezone.utc)
        self._db.execute_write(
            """
            INSERT INTO master_password (password_hash, salt, argon2_params, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?)
            """,
            (key, salt, params_json, now.isoformat(), now.isoformat()),
        )
        logger.info("Master password created")
        secure_zero([bytearray(key)])

    def verify(self, password: str) -> bool:
        """Verify *password* against the stored hash."""
        row = self._db.execute_fetchone(
            "SELECT password_hash, salt, argon2_params FROM master_password LIMIT 1"
        )
        if row is None:
            logger.warning("No master password set")
            return False

        stored_hash, salt, params_json = row
        from securevault.crypto.argon2.argon2_service import Argon2Params
        params = Argon2Params.from_json(params_json)

        candidate = self._argon2.derive_key(password, salt, params)
        match = _constant_time_equal(candidate, stored_hash)
        secure_zero([bytearray(candidate)])
        return match

    def rotate(self, old_password: str, new_password: str) -> None:
        """Rotate the master password.

        Verifies *old_password*, then re-derives and stores a new hash
        using fresh salt and current parameters.
        """
        if not self.verify(old_password):
            raise ValueError("Old password verification failed")

        new_salt = self._salt_gen.argon2_salt()
        new_key = self._argon2.derive_key(new_password, new_salt)
        params_json = self._argon2.params.to_json()
        now = datetime.now(timezone.utc)

        self._db.execute_write(
            """
            UPDATE master_password
            SET password_hash = ?, salt = ?, argon2_params = ?, updated_at = ?
            """,
            (new_key, new_salt, params_json, now.isoformat()),
        )
        logger.info("Master password rotated")
        secure_zero([bytearray(new_key)])


def _constant_time_equal(a: bytes, b: bytes) -> bool:
    """Constant-time comparison to prevent timing attacks."""
    if len(a) != len(b):
        return False
    result = 0
    for x, y in zip(a, b):
        result |= x ^ y
    return result == 0
