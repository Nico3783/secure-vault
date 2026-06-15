"""Import and export vault data."""

from __future__ import annotations

import csv
import json
import logging
from pathlib import Path

from securevault.auth.session_manager import SessionManager
from securevault.crypto.xchacha20.xchacha_service import XChaCha20Service
from securevault.crypto.random.nonce_generator import NonceGenerator
from securevault.vault.credential import Credential
from securevault.vault.credential_repository import CredentialRepository

logger = logging.getLogger(__name__)


class ImportExportService:
    """Import/export credentials to/from JSON and CSV formats."""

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

    # Export 
    def export_json(self, path: Path) -> int:
        """Export all credentials to an encrypted JSON file. Returns count."""
        key = self._require_key()
        creds = self._repo.list_all(include_archived=True)

        payload = []
        for c in creds:
            data = c.to_dict()
            if c.password_encrypted:
                try:
                    data["password"] = self._crypto.decrypt(key, c.password_encrypted).decode()
                except Exception:
                    data["password"] = ""
            else:
                data["password"] = ""
            payload.append(data)

        plaintext = json.dumps(payload, indent=2).encode("utf-8")
        nonce = self._nonce_gen.xchacha20_nonce()
        ciphertext = self._crypto.encrypt(key, plaintext, nonce)
        path.write_bytes(ciphertext)
        logger.info("Exported %d credentials to %s", len(payload), path)
        return len(payload)

    def export_csv(self, path: Path) -> int:
        """Export credentials to an encrypted CSV file."""
        key = self._require_key()
        creds = self._repo.list_all(include_archived=True)

        rows = []
        for c in creds:
            pw = ""
            if c.password_encrypted:
                try:
                    pw = self._crypto.decrypt(key, c.password_encrypted).decode()
                except Exception:
                    pass
            rows.append({
                "title": c.title,
                "username": c.username,
                "password": pw,
                "url": c.url,
                "category_id": c.category_id or "",
                "tags": ",".join(c.tags),
                "is_favourite": int(c.is_favourite),
            })

        plaintext = "\ufeff".encode() + json.dumps(rows, indent=2).encode("utf-8")
        nonce = self._nonce_gen.xchacha20_nonce()
        ciphertext = self._crypto.encrypt(key, plaintext, nonce)
        path.write_bytes(ciphertext)
        logger.info("Exported %d credentials to %s", len(rows), path)
        return len(rows)

    # Import 
    def import_json(self, path: Path) -> int:
        """Import credentials from an encrypted JSON file. Returns count."""
        key = self._require_key()
        ciphertext = path.read_bytes()
        plaintext = self._crypto.decrypt(key, ciphertext)
        payload = json.loads(plaintext.decode("utf-8"))

        count = 0
        for item in payload:
            pw = item.get("password", "")
            pw_enc = b""
            if pw:
                nonce = self._nonce_gen.xchacha20_nonce()
                pw_enc = self._crypto.encrypt(key, pw.encode("utf-8"), nonce)

            cred = Credential(
                title=item.get("title", "Imported"),
                username=item.get("username", ""),
                password_encrypted=pw_enc,
                url=item.get("url", ""),
                category_id=item.get("category_id"),
                tags=item.get("tags", []),
                is_favourite=item.get("is_favourite", False),
            )
            self._repo.add(cred)
            count += 1

        logger.info("Imported %d credentials from %s", count, path)
        return count

    # Helpers 
    def _require_key(self) -> bytes:
        key = self._session.session_key
        if key is None:
            raise PermissionError("Vault is locked")
        return key
