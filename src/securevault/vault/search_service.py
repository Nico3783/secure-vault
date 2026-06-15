"""Search service — delegates to vault.search.SearchService."""

from __future__ import annotations

from securevault.vault.credential import Credential
from securevault.vault.search import SearchFilters, SearchService as _Search

__all__ = ["SearchServiceProxy"]


class SearchServiceProxy:
    """Thin proxy so startup can resolve a single 'search_service' from DI."""

    def __init__(self, impl: _Search) -> None:
        self._impl = impl

    def search(self, filters: SearchFilters) -> list[Credential]:
        return self._impl.search(filters)
