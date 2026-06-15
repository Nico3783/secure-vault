"""Application startup sequence.

Runs all initialisation steps in the correct order:
  1. Ensure data directories exist.
  2. Load configuration.
  3. Initialise database.
  4. Initialise cryptographic services.
  5. Wire dependency container.
"""

from __future__ import annotations

import logging
from pathlib import Path

from securevault.constants import BASE_DIR, DB_DIR, BACKUP_DIR, LOG_DIR, CONFIG_FILE

logger = logging.getLogger(__name__)


class StartupManager:
    """Orchestrates the application startup sequence."""

    def __init__(self, container: "DependencyContainer") -> None:  # noqa: F821
        from securevault.core.dependency_container import DependencyContainer

        if not isinstance(container, DependencyContainer):
            raise TypeError("container must be a DependencyContainer")
        self._container = container

    def run(self) -> None:
        """Execute all startup steps in order."""
        logger.info("Running startup sequence")
        self._ensure_directories()
        self._load_configuration()
        self._initialise_database()
        self._initialise_crypto()
        self._container.wire()
        logger.info("Startup sequence finished")

    # Private Steps 
    def _ensure_directories(self) -> None:
        dirs: list[Path] = [BASE_DIR, DB_DIR, BACKUP_DIR, LOG_DIR]
        for d in dirs:
            d.mkdir(parents=True, exist_ok=True)
        logger.debug("Data directories verified")

    def _load_configuration(self) -> None:
        from securevault.config.settings import Settings

        settings = Settings.load(CONFIG_FILE)
        self._container.register("settings", settings)
        logger.debug("Configuration loaded")

    def _initialise_database(self) -> None:
        from securevault.database.connection import DatabaseManager

        db_manager = DatabaseManager()
        db_manager.initialise()
        self._container.register("database_manager", db_manager)
        logger.debug("Database initialised")

    def _initialise_crypto(self) -> None:
        from securevault.crypto.argon2.argon2_service import Argon2Service
        from securevault.crypto.xchacha20.xchacha_service import XChaCha20Service
        from securevault.crypto.aes_gcm.aes_service import AesGcmService
        from securevault.crypto.random.csprng import CSPRNG

        self._container.register("argon2_service", Argon2Service())
        self._container.register("xchacha_service", XChaCha20Service())
        self._container.register("aes_service", AesGcmService())
        self._container.register("csprng", CSPRNG())
        logger.debug("Cryptographic services initialised")
