"""Category service — business logic over CategoryRepository."""

from __future__ import annotations

import logging

from securevault.vault.categories import Category, CategoryRepository

logger = logging.getLogger(__name__)


class CategoryService:
    """Provides CRUD and query helpers for credential categories."""

    def __init__(self, repo: CategoryRepository) -> None:
        self._repo = repo

    def create(self, name: str, icon: str = "", colour: str = "#4A90D9", sort_order: int = 0) -> str:
        cat = Category(name=name, icon=icon, colour=colour, sort_order=sort_order)
        return self._repo.add(cat)

    def get(self, category_id: str) -> Category | None:
        return self._repo.get(category_id)

    def list_all(self) -> list[Category]:
        return self._repo.list_all()

    def update(self, cat: Category) -> None:
        self._repo.update(cat)

    def delete(self, category_id: str) -> None:
        self._repo.delete(category_id)

    def count(self) -> int:
        return len(self._repo.list_all())
