"""Credential service — business logic for credential operations."""

from __future__ import annotations

import logging

from securevault.auth.session_manager import SessionManager
from securevault.crypto.xchacha20.xchacha_service import XChaCha20Service
from securevault.crypto.random.nonce_generator import NonceGenerator
from securevault.vault.credential import Credential
from securevault.vault.credential_repository import CredentialRepository

logger = logging.getLogger(__name__)


class CredentialService:
    """Encrypts, stores, and retrieves credentials."""

    def __init__(
        self,
        repo: CredentialRepository,
        session: SessionManager,
        crypto: XChaCha20Service,
        nonce_gen: NonceGenerator,
    ) -> None:
        self._repo = repo
        self._session = session
        self._crypto = crypto
        self._nonce_gen = nonce_gen

    def add_credential(
        self,
        title: str,
        username: str,
        password_plaintext: str,
        url: str = "",
        notes_plaintext: str = "",
        category_id: str | None = None,
        tags: list[str] | None = None,
    ) -> str:
        """Encrypt and store a new credential. Returns the credential ID."""
        key = self._require_key()
        nonce = self._nonce_gen.xchacha20_nonce()

        password_enc = self._crypto.encrypt(key, password_plaintext.encode("utf-8"), nonce)
        notes_enc = b""
        if notes_plaintext:
            notes_nonce = self._nonce_gen.xchacha20_nonce()
            notes_enc = self._crypto.encrypt(key, notes_plaintext.encode("utf-8"), notes_nonce)

        cred = Credential(
            title=title,
            username=username,
            password_encrypted=password_enc,
            url=url,
            notes_encrypted=notes_enc,
            category_id=category_id,
            tags=tags or [],
        )
        cred_id = self._repo.add(cred)
        logger.info("Stored credential '%s'", title)
        return cred_id

    def get_credential(self, credential_id: str) -> dict | None:
        """Retrieve and decrypt a single credential."""
        cred = self._repo.get(credential_id)
        if cred is None:
            return None
        return self._decrypt_credential(cred)

    def list_credentials(self, include_archived: bool = False) -> list[dict]:
        """List all credentials (passwords returned encrypted)."""
        return [c.to_dict() for c in self._repo.list_all(include_archived)]

    def search(self, query: str) -> list[dict]:
        return [c.to_dict() for c in self._repo.search(query)]

    def update_credential(self, cred: Credential) -> None:
        self._repo.update(cred)

    def delete_credential(self, credential_id: str) -> None:
        self._repo.delete(credential_id)

    def toggle_favourite(self, credential_id: str) -> None:
        cred = self._repo.get(credential_id)
        if cred:
            cred.is_favourite = not cred.is_favourite
            self._repo.update(cred)

    # Internal 
    def _decrypt_credential(self, cred: Credential) -> dict:
        """Decrypt password and notes of a credential for display."""
        key = self._require_key()
        data = cred.to_dict()

        if cred.password_encrypted:
            try:
                plaintext = self._crypto.decrypt(key, cred.password_encrypted)
                data["password"] = plaintext.decode("utf-8")
            except Exception:
                data["password"] = "[decryption failed]"
                logger.error("Failed to decrypt password for %s", cred.id)

        if cred.notes_encrypted:
            try:
                plaintext = self._crypto.decrypt(key, cred.notes_encrypted)
                data["notes"] = plaintext.decode("utf-8")
            except Exception:
                data["notes"] = ""
        else:
            data["notes"] = ""

        return data

    def _require_key(self) -> bytes:
        key = self._session.session_key
        if key is None:
            raise PermissionError("Vault is locked — cannot access credentials")
        return key
