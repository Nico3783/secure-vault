"""Configuration service — loads and persists application settings via the database."""

from __future__ import annotations

import json
import logging
from pathlib import Path

from securevault.config.settings import Settings
from securevault.config.security_settings import SecuritySettings
from securevault.config.crypto_settings import CryptoSettings
from securevault.config.ui_settings import UISettings
from securevault.database.connection import DatabaseManager

logger = logging.getLogger(__name__)

_SETTINGS_KEY = "settings_json"


class ConfigurationService:
    """Loads application settings from the database and exposes them.

    The full ``Settings`` object is serialised as a single JSON blob
    stored under the ``settings_json`` key in the ``app_settings`` table.
    """

    def __init__(self, db: DatabaseManager, data_dir: Path) -> None:
        self._db = db
        self._data_dir = data_dir

    def load(self) -> Settings:
        """Load settings from the database, falling back to defaults."""
        row = self._db.execute_fetchone(
            "SELECT value FROM app_settings WHERE key = ?", (_SETTINGS_KEY,)
        )
        if row is None:
            logger.info("No persisted settings — using defaults")
            return Settings()

        try:
            raw = json.loads(row[0])
            return Settings(
                security=SecuritySettings(**raw.get("security", {})),
                crypto=CryptoSettings(**raw.get("crypto", {})),
                ui=UISettings(**raw.get("ui", {})),
            )
        except Exception:
            logger.exception("Failed to parse persisted settings — using defaults")
            return Settings()

    def save(self, settings: Settings) -> None:
        """Persist settings to the database."""
        data = {
            "security": {
                "session_timeout_seconds": settings.security.session_timeout_seconds,
                "max_login_attempts": settings.security.max_login_attempts,
                "lockout_duration_seconds": settings.security.lockout_duration_seconds,
                "clipboard_clear_seconds": settings.security.clipboard_clear_seconds,
                "min_password_length": settings.security.min_password_length,
            },
            "crypto": {
                "preferred_algorithm": settings.crypto.preferred_algorithm,
            },
            "ui": {
                "window_min_width": settings.ui.window_min_width,
                "window_min_height": settings.ui.window_min_height,
                "theme": settings.ui.theme,
                "show_tray_icon": settings.ui.show_tray_icon,
                "compact_mode": settings.ui.compact_mode,
            },
        }
        self._db.execute_write(
            "INSERT OR REPLACE INTO app_settings (key, value) VALUES (?, ?)",
            (_SETTINGS_KEY, json.dumps(data)),
        )
        logger.info("Settings saved to database")

    def get(self, key: str, default: str = "") -> str:
        """Read a single arbitrary key from app_settings."""
        row = self._db.execute_fetchone(
            "SELECT value FROM app_settings WHERE key = ?", (key,)
        )
        return row[0] if row else default

    def set(self, key: str, value: str) -> None:
        """Write a single arbitrary key to app_settings."""
        self._db.execute_write(
            "INSERT OR REPLACE INTO app_settings (key, value) VALUES (?, ?)",
            (key, value),
        )
