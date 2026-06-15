"""SQLite database connection manager.

Provides a thread-safe, WAL-mode connection with foreign-key enforcement
and automatic initialisation of the schema.
"""

from __future__ import annotations

import logging
import sqlite3
from pathlib import Path
from typing import Optional

from securevault.constants import (
    DB_FILE,
    DB_PRAGMA_FOREIGN_KEYS,
    DB_PRAGMA_JOURNAL_MODE,
    DB_PRAGMA_BUSY_TIMEOUT,
)

logger = logging.getLogger(__name__)


class DatabaseManager:
    """Manages the lifecycle of the SQLite connection."""

    def __init__(self, db_path: Optional[Path] = None) -> None:
        self._db_path = db_path or DB_FILE
        self._connection: Optional[sqlite3.Connection] = None

    # Lifecycle 
    def initialise(self) -> None:
        """Open the connection, apply pragmas, and create tables."""
        self._db_path.parent.mkdir(parents=True, exist_ok=True)
        self._connection = sqlite3.connect(
            str(self._db_path),
            check_same_thread=False,
        )
        self._connection.row_factory = sqlite3.Row
        self._apply_pragmas()
        self._create_schema()
        logger.info("Database initialised at %s", self._db_path)

    def close(self) -> None:
        if self._connection is not None:
            self._connection.close()
            self._connection = None
            logger.debug("Database connection closed")

    @property
    def connection(self) -> sqlite3.Connection:
        if self._connection is None:
            raise RuntimeError("Database not initialised — call initialise() first")
        return self._connection

    # Internal 
    def _apply_pragmas(self) -> None:
        cur = self._connection.cursor()
        cur.execute(DB_PRAGMA_FOREIGN_KEYS)
        cur.execute(DB_PRAGMA_JOURNAL_MODE)
        cur.execute(DB_PRAGMA_BUSY_TIMEOUT)
        self._connection.commit()
        logger.debug("SQLite pragmas applied")

    def _create_schema(self) -> None:
        from securevault.database.schema import apply_schema

        apply_schema(self._connection)

    # Query helpers
    def execute_fetchone(self, query: str, params: tuple = ()) -> Optional[tuple]:
        """Execute a query and return a single row, or None."""
        if self._connection is None:
            raise RuntimeError("Database not initialised")
        cur = self._connection.cursor()
        cur.execute(query, params)
        return cur.fetchone()

    def execute_fetchall(self, query: str, params: tuple = ()) -> list[tuple]:
        """Execute a query and return all rows."""
        if self._connection is None:
            raise RuntimeError("Database not initialised")
        cur = self._connection.cursor()
        cur.execute(query, params)
        return cur.fetchall()

    def execute_write(self, query: str, params: tuple = ()) -> None:
        """Execute a write query and commit."""
        if self._connection is None:
            raise RuntimeError("Database not initialised")
        cur = self._connection.cursor()
        cur.execute(query, params)
        self._connection.commit()
