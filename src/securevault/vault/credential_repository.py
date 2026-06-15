"""Credential repository — CRUD operations for the credentials table."""

from __future__ import annotations

import json
import logging
import sqlite3
from datetime import datetime, timezone
from typing import Optional

from securevault.database.connection import DatabaseManager
from securevault.vault.credential import Credential

logger = logging.getLogger(__name__)


class CredentialRepository:
    """Persistence layer for credentials."""

    def __init__(self, db: DatabaseManager) -> None:
        self._db = db

    # Create 
    def add(self, cred: Credential) -> str:
        """Insert a new credential and return its generated ID."""
        import secrets
        cred_id = secrets.token_hex(16)
        now = datetime.now(timezone.utc).isoformat()
        tags_json = json.dumps(cred.tags)

        self._db.execute_write(
            """
            INSERT INTO credentials
                (id, title, username, password_encrypted, url, notes_encrypted,
                 category_id, tags, created_at, updated_at, is_favourite, is_archived)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                cred_id,
                cred.title,
                cred.username,
                cred.password_encrypted,
                cred.url,
                cred.notes_encrypted,
                cred.category_id,
                tags_json,
                now,
                now,
                int(cred.is_favourite),
                int(cred.is_archived),
            ),
        )
        logger.info("Created credential '%s' (%s)", cred.title, cred_id)
        return cred_id

    # Read 
    def get(self, credential_id: str) -> Credential | None:
        row = self._db.execute_fetchone(
            "SELECT * FROM credentials WHERE id = ?", (credential_id,)
        )
        return self._row_to_credential(row) if row else None

    def list_all(self, include_archived: bool = False) -> list[Credential]:
        if include_archived:
            rows = self._db.execute_fetchall("SELECT * FROM credentials ORDER BY title")
        else:
            rows = self._db.execute_fetchall(
                "SELECT * FROM credentials WHERE is_archived = 0 ORDER BY title"
            )
        return [self._row_to_credential(r) for r in rows]

    def search(self, query: str) -> list[Credential]:
        pattern = f"%{query}%"
        rows = self._db.execute_fetchall(
            """
            SELECT * FROM credentials
            WHERE (title LIKE ? OR username LIKE ? OR url LIKE ?)
              AND is_archived = 0
            ORDER BY title
            """,
            (pattern, pattern, pattern),
        )
        return [self._row_to_credential(r) for r in rows]

    # Update 
    def update(self, cred: Credential) -> None:
        if cred.id is None:
            raise ValueError("Cannot update credential without an ID")
        now = datetime.now(timezone.utc).isoformat()
        self._db.execute_write(
            """
            UPDATE credentials
            SET title = ?, username = ?, password_encrypted = ?, url = ?,
                notes_encrypted = ?, category_id = ?, tags = ?,
                updated_at = ?, is_favourite = ?, is_archived = ?
            WHERE id = ?
            """,
            (
                cred.title,
                cred.username,
                cred.password_encrypted,
                cred.url,
                cred.notes_encrypted,
                cred.category_id,
                json.dumps(cred.tags),
                now,
                int(cred.is_favourite),
                int(cred.is_archived),
                cred.id,
            ),
        )
        logger.info("Updated credential %s", cred.id)

    # Delete 
    def delete(self, credential_id: str) -> None:
        self._db.execute_write("DELETE FROM credentials WHERE id = ?", (credential_id,))
        logger.info("Deleted credential %s", credential_id)

    def archive(self, credential_id: str) -> None:
        self._db.execute_write(
            "UPDATE credentials SET is_archived = 1 WHERE id = ?", (credential_id,)
        )

    def restore(self, credential_id: str) -> None:
        self._db.execute_write(
            "UPDATE credentials SET is_archived = 0 WHERE id = ?", (credential_id,)
        )

    # Helpers 
    def _row_to_credential(self, row: sqlite3.Row) -> Credential:
        """Convert a database Row to a Credential dataclass."""
        created = row["created_at"]
        updated = row["updated_at"]
        return Credential(
            id=row["id"],
            title=row["title"],
            username=row["username"],
            password_encrypted=row["password_encrypted"],
            url=row["url"],
            notes_encrypted=row["notes_encrypted"],
            category_id=row["category_id"],
            tags=json.loads(row["tags"]) if row["tags"] else [],
            created_at=datetime.fromisoformat(created) if created else datetime.now(timezone.utc),
            updated_at=datetime.fromisoformat(updated) if updated else datetime.now(timezone.utc),
            is_favourite=bool(row["is_favourite"]),
            is_archived=bool(row["is_archived"]),
        )
