"""Vault service — high-level facade for all vault operations."""

from __future__ import annotations

import logging
from typing import Any

from securevault.auth.session_manager import SessionManager
from securevault.vault.credential import Credential
from securevault.vault.credential_repository import CredentialRepository
from securevault.vault.credential_service import CredentialService
from securevault.vault.search import SearchFilters, SearchService

logger = logging.getLogger(__name__)


class VaultService:
    """Unified entry-point for credential CRUD and search."""

    def __init__(
        self,
        credential_service: CredentialService,
        credential_repo: CredentialRepository,
        search_service: SearchService,
        session: SessionManager,
    ) -> None:
        self._cred_svc = credential_service
        self._repo = credential_repo
        self._search = search_service
        self._session = session

    # Credential operations 
    def add_credential(self, **kwargs: Any) -> str:
        return self._cred_svc.add_credential(**kwargs)

    def get_credential(self, credential_id: str) -> dict | None:
        return self._cred_svc.get_credential(credential_id)

    def list_credentials(self, include_archived: bool = False) -> list[dict]:
        return self._cred_svc.list_credentials(include_archived)

    def update_credential(self, cred: Credential) -> None:
        self._cred_svc.update_credential(cred)

    def delete_credential(self, credential_id: str) -> None:
        self._cred_svc.delete_credential(credential_id)

    def toggle_favourite(self, credential_id: str) -> None:
        self._cred_svc.toggle_favourite(credential_id)

    def archive_credential(self, credential_id: str) -> None:
        self._repo.archive(credential_id)
        logger.info("Archived credential %s", credential_id)

    def restore_credential(self, credential_id: str) -> None:
        self._repo.restore(credential_id)
        logger.info("Restored credential %s", credential_id)

    # Search 
    def search(self, filters: SearchFilters) -> list[Credential]:
        return self._search.search(filters)

    # Status 
    def is_unlocked(self) -> bool:
        return self._session.session_key is not None

    def credential_count(self) -> int:
        return len(self._repo.list_all(include_archived=False))
