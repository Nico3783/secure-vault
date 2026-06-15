"""Backup service.

Creates timestamped, encrypted backup files of the entire vault database.
"""

from __future__ import annotations

import logging
import shutil
from datetime import datetime, timezone
from pathlib import Path

from securevault.config.settings import Settings
from securevault.crypto.xchacha20.xchacha_service import XChaCha20Service
from securevault.crypto.random.csprng import CSPRNG
from securevault.crypto.random.nonce_generator import NonceGenerator
from securevault.auth.session_manager import SessionManager
from securevault.database.connection import DatabaseManager

logger = logging.getLogger(__name__)


class BackupService:
    """Creates and manages encrypted vault backups."""

    def __init__(
        self,
        db: DatabaseManager,
        session: SessionManager,
        crypto: XChaCha20Service,
        nonce_gen: NonceGenerator,
        settings: Settings,
    ) -> None:
        self._db = db
        self._session = session
        self._crypto = crypto
        self._nonce_gen = nonce_gen
        self._settings = settings

    def create_backup(self, password: str | None = None) -> Path:
        """Create an encrypted backup of the vault database.

        Uses the session key if the vault is unlocked, otherwise derives
        a key from *password*.
        """
        if password is not None:
            from securevault.crypto.argon2.argon2_service import Argon2Service
            from securevault.crypto.random.salt_generator import SaltGenerator
            argon2 = Argon2Service()
            salt = SaltGenerator().argon2_salt()
            key = argon2.derive_key(password, salt)
        else:
            key = self._session.session_key
            if key is None:
                raise PermissionError("Vault is locked — provide a password for backup")

        backup_dir = Path(self._settings.data_dir) / "backups"
        backup_dir.mkdir(parents=True, exist_ok=True)

        timestamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
        db_path = Path(self._settings.data_dir) / "vault.db"
        backup_path = backup_dir / f"vault_backup_{timestamp}.db"
        enc_path = backup_path.with_suffix(".db.enc")

        # Copy then encrypt
        shutil.copy2(db_path, backup_path)
        plaintext = backup_path.read_bytes()
        nonce = self._nonce_gen.xchacha20_nonce()
        ciphertext = self._crypto.encrypt(key, plaintext, nonce)
        enc_path.write_bytes(ciphertext)
        backup_path.unlink()  # Remove unencrypted copy

        logger.info("Backup created: %s", enc_path)
        return enc_path

    def list_backups(self) -> list[Path]:
        """Return sorted list of backup files."""
        backup_dir = Path(self._settings.data_dir) / "backups"
        if not backup_dir.exists():
            return []
        return sorted(backup_dir.glob("*.db.enc"))

    def restore_backup(self, backup_path: Path, password: str | None = None) -> None:
        """Decrypt and restore a backup file."""
        if password is not None:
            from securevault.crypto.argon2.argon2_service import Argon2Service
            from securevault.crypto.random.salt_generator import SaltGenerator
            argon2 = Argon2Service()
            salt = SaltGenerator().argon2_salt()
            key = argon2.derive_key(password, salt)
        else:
            key = self._session.session_key
            if key is None:
                raise PermissionError("Vault is locked — provide a password for restore")

        ciphertext = backup_path.read_bytes()
        plaintext = self._crypto.decrypt(key, ciphertext)

        db_path = Path(self._settings.data_dir) / "vault.db"
        db_path.write_bytes(plaintext)
        logger.info("Restored vault from %s", backup_path)
