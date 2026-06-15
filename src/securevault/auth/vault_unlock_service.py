"""Vault unlock service.

Orchestrates the full unlock flow: master-password verification →
DEK derivation/retrieval → session activation.
"""

from __future__ import annotations

import logging

from securevault.auth.master_password_service import MasterPasswordService
from securevault.auth.session_manager import SessionManager
from securevault.crypto.argon2.argon2_service import Argon2Service
from securevault.crypto.random.salt_generator import SaltGenerator
from securevault.database.connection import DatabaseManager

logger = logging.getLogger(__name__)


class VaultUnlockService:
    """High-level unlock / lock orchestration."""

    def __init__(
        self,
        db: DatabaseManager,
        argon2: Argon2Service,
        master_pw_service: MasterPasswordService,
        session_mgr: SessionManager,
    ) -> None:
        self._db = db
        self._argon2 = argon2
        self._master_pw = master_pw_service
        self._session = session_mgr

    def unlock(self, password: str) -> bool:
        """Verify *password* and unlock the vault.

        Returns True on success.
        """
        if self._session.is_unlocked:
            logger.warning("Vault already unlocked")
            return True

        if not self._master_pw.verify(password):
            logger.warning("Master password verification failed")
            return False

        # Retrieve stored salt and derive the same DEK
        row = self._db.execute_fetchone(
            "SELECT salt, argon2_params FROM master_password LIMIT 1"
        )
        if row is None:
            logger.error("No master password record found")
            return False

        from securevault.crypto.argon2.argon2_service import Argon2Params
        salt, params_json = row
        params = Argon2Params.from_json(params_json)
        dek = self._argon2.derive_key(password, salt, params)

        self._session.unlock(dek)
        logger.info("Vault unlocked successfully")
        return True

    def lock(self) -> None:
        """Lock the vault and wipe the in-memory key."""
        self._session.lock()
        logger.info("Vault locked")
