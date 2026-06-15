"""Application shutdown sequence.

Runs teardown in reverse order:
  1. Wipe sensitive data from memory.
  2. Close database connections.
  3. Flush logs.
"""

from __future__ import annotations

import logging
from typing import Any

from securevault.security.memory.memory_cleaner import MemoryCleaner

logger = logging.getLogger(__name__)


class ShutdownManager:
    """Orchestrates application shutdown and resource cleanup."""

    def __init__(self, container: "DependencyContainer") -> None:  # noqa: F821
        from securevault.core.dependency_container import DependencyContainer

        if not isinstance(container, DependencyContainer):
            raise TypeError("container must be a DependencyContainer")
        self._container = container

    def run(self) -> None:
        """Execute all shutdown steps."""
        logger.info("Running shutdown sequence")
        self._wipe_sensitive_data()
        self._close_database()
        self._flush_logs()
        logger.info("Shutdown sequence finished")

    def _wipe_sensitive_data(self) -> None:
        try:
            cleaner = MemoryCleaner()
            cleaner.wipe_all()
            logger.debug("Sensitive data wiped from memory")
        except Exception:
            logger.exception("Error wiping sensitive data")

    def _close_database(self) -> None:
        try:
            db: Any = self._container.resolve("database_manager")
            if db is not None:
                db.close()
                logger.debug("Database connection closed")
        except KeyError:
            pass
        except Exception:
            logger.exception("Error closing database")

    def _flush_logs(self) -> None:
        for handler in logging.root.handlers:
            handler.flush()
