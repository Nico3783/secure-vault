"""Duplicate credential detector."""

from __future__ import annotations

import logging
from dataclasses import dataclass

from securevault.auth.session_manager import SessionManager
from securevault.crypto.xchacha20.xchacha_service import XChaCha20Service
from securevault.vault.credential_repository import CredentialRepository

logger = logging.getLogger(__name__)


@dataclass
class DuplicateGroup:
    """A set of credentials sharing the same password."""

    password_hash: str  # Not the actual password — just a label
    credential_ids: list[str]
    titles: list[str]


class DuplicateDetector:
    """Finds credentials that share the same password."""

    def __init__(
        self,
        repo: CredentialRepository,
        session: SessionManager,
        crypto: XChaCha20Service,
    ) -> None:
        self._repo = repo
        self._session = session
        self._crypto = crypto

    def find_duplicates(self) -> list[DuplicateGroup]:
        """Return groups of credentials with identical passwords."""
        key = self._session.session_key
        if key is None:
            raise PermissionError("Vault is locked")

        creds = self._repo.list_all()
        pw_map: dict[str, list[tuple[str, str]]] = {}

        for c in creds:
            if not c.password_encrypted:
                continue
            try:
                pw = self._crypto.decrypt(key, c.password_encrypted).decode("utf-8")
            except Exception:
                continue
            pw_map.setdefault(pw, []).append((c.id or "", c.title))

        duplicates = []
        for pw, entries in pw_map.items():
            if len(entries) > 1:
                duplicates.append(DuplicateGroup(
                    password_hash=hash(pw).__repr__(),
                    credential_ids=[e[0] for e in entries],
                    titles=[e[1] for e in entries],
                ))

        logger.info("Found %d duplicate password groups", len(duplicates))
        return duplicates
