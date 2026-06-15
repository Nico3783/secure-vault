"""Credential search service with advanced filtering."""

from __future__ import annotations

import logging
from dataclasses import dataclass, field
from typing import Optional

from securevault.vault.credential import Credential
from securevault.vault.credential_repository import CredentialRepository

logger = logging.getLogger(__name__)


@dataclass
class SearchFilters:
    """Advanced search filters."""

    query: str = ""
    category_id: str | None = None
    tags: list[str] = field(default_factory=list)
    is_favourite: bool | None = None
    is_archived: bool = False


class SearchService:
    """Provides full-text and filtered credential search."""

    def __init__(self, repo: CredentialRepository) -> None:
        self._repo = repo

    def search(self, filters: SearchFilters) -> list[Credential]:
        """Run a filtered search across credentials."""
        results = self._repo.list_all(include_archived=filters.is_archived)

        if filters.query:
            q = filters.query.lower()
            results = [
                c for c in results
                if q in c.title.lower() or q in c.username.lower() or q in c.url.lower()
            ]

        if filters.category_id is not None:
            results = [c for c in results if c.category_id == filters.category_id]

        if filters.tags:
            tag_set = set(filters.tags)
            results = [c for c in results if tag_set & set(c.tags)]

        if filters.is_favourite is not None:
            results = [c for c in results if c.is_favourite == filters.is_favourite]

        logger.debug("Search returned %d results", len(results))
        return results
