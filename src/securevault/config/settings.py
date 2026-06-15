"""Application settings model.

Centralises all configurable values with sensible defaults and
validation.  Settings are persisted as JSON via *Settings.load / save*.
"""

from __future__ import annotations

import json
import logging
from dataclasses import dataclass, field, asdict
from pathlib import Path
from typing import Any

from securevault.config.security_settings import SecuritySettings
from securevault.config.crypto_settings import CryptoSettings
from securevault.config.ui_settings import UISettings

logger = logging.getLogger(__name__)


@dataclass
class Settings:
    """Top-level application settings."""

    security: SecuritySettings = field(default_factory=SecuritySettings)
    crypto: CryptoSettings = field(default_factory=CryptoSettings)
    ui: UISettings = field(default_factory=UISettings)

    # Serialisation 
    def save(self, path: Path) -> None:
        """Persist settings to *path* as indented JSON."""
        path.parent.mkdir(parents=True, exist_ok=True)
        data = asdict(self)
        path.write_text(json.dumps(data, indent=2), encoding="utf-8")
        logger.debug("Settings saved to %s", path)

    @classmethod
    def load(cls, path: Path) -> "Settings":
        """Load settings from *path*, returning defaults on any error."""
        if not path.exists():
            logger.info("No settings file found — using defaults")
            return cls()
        try:
            raw = json.loads(path.read_text(encoding="utf-8"))
            return cls(
                security=SecuritySettings(**raw.get("security", {})),
                crypto=CryptoSettings(**raw.get("crypto", {})),
                ui=UISettings(**raw.get("ui", {})),
            )
        except Exception:
            logger.exception("Failed to load settings from %s — using defaults", path)
            return cls()
