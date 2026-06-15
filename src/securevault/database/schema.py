"""Database schema definition.

Creates all tables required by SecureVault.  The schema is applied
idempotently via *CREATE TABLE IF NOT EXISTS*.
"""

from __future__ import annotations

import logging
import sqlite3

logger = logging.getLogger(__name__)

_SCHEMA_SQL = """
-- Master password verification record
CREATE TABLE IF NOT EXISTS master_password (
    id              INTEGER PRIMARY KEY CHECK (id = 1),
    salt            BLOB    NOT NULL,
    verify_hash     BLOB    NOT NULL,
    argon2_params   TEXT    NOT NULL,
    created_at      TEXT    NOT NULL DEFAULT (datetime('now')),
    updated_at      TEXT    NOT NULL DEFAULT (datetime('now'))
);

-- Encrypted vault credentials
CREATE TABLE IF NOT EXISTS credentials (
    id              TEXT    PRIMARY KEY,
    category_id     TEXT,
    title           TEXT    NOT NULL,
    username        TEXT,
    password_encrypted BLOB NOT NULL,
    url             TEXT,
    notes_encrypted BLOB,
    tags            TEXT,
    is_favourite    INTEGER NOT NULL DEFAULT 0,
    is_archived     INTEGER NOT NULL DEFAULT 0,
    created_at      TEXT    NOT NULL DEFAULT (datetime('now')),
    updated_at      TEXT    NOT NULL DEFAULT (datetime('now')),
    FOREIGN KEY (category_id) REFERENCES categories(id) ON DELETE SET NULL
);

-- Credential categories
CREATE TABLE IF NOT EXISTS categories (
    id              TEXT    PRIMARY KEY,
    name            TEXT    NOT NULL,
    icon            TEXT,
    sort_order      INTEGER NOT NULL DEFAULT 0,
    created_at      TEXT    NOT NULL DEFAULT (datetime('now'))
);

-- Security audit log
CREATE TABLE IF NOT EXISTS audit_log (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    event_type      TEXT    NOT NULL,
    severity        TEXT    NOT NULL DEFAULT 'info',
    details         TEXT,
    ip_address      TEXT,
    created_at      TEXT    NOT NULL DEFAULT (datetime('now'))
);

-- Backup metadata
CREATE TABLE IF NOT EXISTS backups (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    filename        TEXT    NOT NULL,
    size_bytes      INTEGER NOT NULL,
    checksum        TEXT    NOT NULL,
    created_at      TEXT    NOT NULL DEFAULT (datetime('now'))
);

-- Application settings (key-value)
CREATE TABLE IF NOT EXISTS app_settings (
    key             TEXT    PRIMARY KEY,
    value           TEXT    NOT NULL,
    updated_at      TEXT    NOT NULL DEFAULT (datetime('now'))
);

-- Indexes
CREATE INDEX IF NOT EXISTS idx_credentials_category ON credentials(category_id);
CREATE INDEX IF NOT EXISTS idx_credentials_favorite ON credentials(is_favourite);
CREATE INDEX IF NOT EXISTS idx_audit_log_type ON audit_log(event_type);
CREATE INDEX IF NOT EXISTS idx_audit_log_created ON audit_log(created_at);
"""


def apply_schema(connection: sqlite3.Connection) -> None:
    """Execute the schema SQL against *connection*."""
    connection.executescript(_SCHEMA_SQL)
    connection.commit()
    logger.debug("Database schema applied")
