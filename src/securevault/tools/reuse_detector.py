"""Password reuse detector."""

from __future__ import annotations

import logging
from dataclasses import dataclass

from securevault.auth.session_manager import SessionManager
from securevault.crypto.xchacha20.xchacha_service import XChaCha20Service
from securevault.vault.credential_repository import CredentialRepository

logger = logging.getLogger(__name__)


@dataclass
class ReuseEntry:
    """A credential whose password appears elsewhere."""

    credential_id: str
    title: str
    reused_with: list[str]  # titles of other credentials sharing this password


class ReuseDetector:
    """Identifies passwords that are reused across multiple credentials."""

    def __init__(
        self,
        repo: CredentialRepository,
        session: SessionManager,
        crypto: XChaCha20Service,
    ) -> None:
        self._repo = repo
        self._session = session
        self._crypto = crypto

    def detect(self) -> list[ReuseEntry]:
        """Return all credentials whose password is reused."""
        key = self._session.session_key
        if key is None:
            raise PermissionError("Vault is locked")

        creds = self._repo.list_all()
        pw_map: dict[str, list[str]] = {}

        for c in creds:
            if not c.password_encrypted:
                continue
            try:
                pw = self._crypto.decrypt(key, c.password_encrypted).decode("utf-8")
            except Exception:
                continue
            pw_map.setdefault(pw, []).append(c.title)

        entries = []
        for pw, titles in pw_map.items():
            if len(titles) > 1:
                for t in titles:
                    others = [x for x in titles if x != t]
                    entries.append(ReuseEntry(
                        credential_id="", title=t, reused_with=others,
                    ))

        logger.info("Detected %d reused passwords", len(entries))
        return entries
