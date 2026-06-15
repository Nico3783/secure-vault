"""Database migration framework.

Provides a versioned, forward-only migration system.  Each migration is a
named callable that receives a *sqlite3.Connection*.  The applied version
is tracked in the ``app_settings`` table.
"""

from __future__ import annotations

import logging
import sqlite3
from typing import Callable

logger = logging.getLogger(__name__)

# Registry of migrations in order.
_MIGRATIONS: list[tuple[int, str, Callable[[sqlite3.Connection], None]]] = []


def _register(version: int, name: str) -> Callable:
    """Decorator that registers a migration function."""

    def decorator(fn: Callable[[sqlite3.Connection], None]) -> Callable:
        _MIGRATIONS.append((version, name, fn))
        return fn

    return decorator


def _get_current_version(conn: sqlite3.Connection) -> int:
    try:
        row = conn.execute(
            "SELECT value FROM app_settings WHERE key = 'schema_version'"
        ).fetchone()
        return int(row[0]) if row else 0
    except sqlite3.OperationalError:
        return 0


def _set_current_version(conn: sqlite3.Connection, version: int) -> None:
    conn.execute(
        "INSERT OR REPLACE INTO app_settings (key, value, updated_at) "
        "VALUES ('schema_version', ?, datetime('now'))",
        (str(version),),
    )
    conn.commit()


def run_migrations(conn: sqlite3.Connection) -> None:
    """Apply all pending migrations in order."""
    current = _get_current_version(conn)
    pending = [(v, n, fn) for v, n, fn in _MIGRATIONS if v > current]
    if not pending:
        logger.debug("Database schema is up to date (version %d)", current)
        return
    for version, name, fn in pending:
        logger.info("Applying migration %d: %s", version, name)
        fn(conn)
        _set_current_version(conn, version)
    logger.info("Migrations complete — now at version %d", _MIGRATIONS[-1][0])
