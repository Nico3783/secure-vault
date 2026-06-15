"""Category data model and repository."""

from __future__ import annotations

import json
import logging
import secrets
from dataclasses import dataclass, field
from datetime import datetime, timezone

from securevault.database.connection import DatabaseManager

logger = logging.getLogger(__name__)


@dataclass
class Category:
    """A user-defined credential category."""

    id: str | None = None
    name: str = ""
    icon: str = ""
    colour: str = "#4A90D9"
    sort_order: int = 0
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))


class CategoryRepository:
    """Persistence layer for credential categories."""

    def __init__(self, db: DatabaseManager) -> None:
        self._db = db

    def add(self, cat: Category) -> str:
        cat_id = secrets.token_hex(8)
        self._db.execute_write(
            """
            INSERT INTO categories (id, name, icon, colour, sort_order, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (cat_id, cat.name, cat.icon, cat.colour, cat.sort_order, cat.created_at.isoformat()),
        )
        logger.info("Created category '%s'", cat.name)
        return cat_id

    def get(self, category_id: str) -> Category | None:
        row = self._db.execute_fetchone(
            "SELECT * FROM categories WHERE id = ?", (category_id,)
        )
        return self._row_to_category(row) if row else None

    def list_all(self) -> list[Category]:
        rows = self._db.execute_fetchall("SELECT * FROM categories ORDER BY sort_order, name")
        return [self._row_to_category(r) for r in rows]

    def update(self, cat: Category) -> None:
        if cat.id is None:
            raise ValueError("Category must have an ID")
        self._db.execute_write(
            "UPDATE categories SET name = ?, icon = ?, colour = ?, sort_order = ? WHERE id = ?",
            (cat.name, cat.icon, cat.colour, cat.sort_order, cat.id),
        )

    def delete(self, category_id: str) -> None:
        self._db.execute_write("DELETE FROM categories WHERE id = ?", (category_id,))
        logger.info("Deleted category %s", category_id)

    def _row_to_category(self, row: tuple) -> Category:
        return Category(
            id=row[0],
            name=row[1],
            icon=row[2],
            colour=row[3],
            sort_order=row[4],
            created_at=datetime.fromisoformat(row[5]),
        )
