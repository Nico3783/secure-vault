"""Credential data model."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Optional


@dataclass
class Credential:
    """Represents a single stored credential entry."""

    id: str | None = None
    title: str = ""
    username: str = ""
    password_encrypted: bytes = b""
    url: str = ""
    notes_encrypted: bytes = b""
    category_id: str | None = None
    tags: list[str] = field(default_factory=list)
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    is_favourite: bool = False
    is_archived: bool = False

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "title": self.title,
            "username": self.username,
            "url": self.url,
            "category_id": self.category_id,
            "tags": self.tags,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
            "is_favourite": self.is_favourite,
            "is_archived": self.is_archived,
        }
