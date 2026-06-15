"""Core application lifecycle manager.

This module owns the top-level SecureVaultApp class which orchestrates
startup, main-loop, and shutdown of the entire application.
"""

from __future__ import annotations

import logging
import sys
from typing import Optional

from securevault.core.startup import StartupManager
from securevault.core.shutdown import ShutdownManager
from securevault.core.dependency_container import DependencyContainer
from securevault.core.event_bus import EventBus

logger = logging.getLogger(__name__)


class SecureVaultApp:
    """Top-level application object.

    Responsibilities:
        * Create and wire the dependency container.
        * Run startup sequence (database, config, crypto).
        * Launch the UI main-loop.
        * Run shutdown sequence (wipe memory, close DB).
    """

    def __init__(self) -> None:
        self._event_bus = EventBus()
        self._container = DependencyContainer(event_bus=self._event_bus)
        self._startup = StartupManager(container=self._container)
        self._shutdown: Optional[ShutdownManager] = None
        self._running = False

    # Public API 
    def run(self) -> int:
        """Execute the full application lifecycle.

        Returns:
            Exit code: 0 for clean exit, non-zero for error.
        """
        try:
            self._startup.run()
            self._shutdown = ShutdownManager(container=self._container)
            self._running = True
            logger.info("Startup complete — launching UI")

            from securevault.ui.app import SecureVaultUI

            ui = SecureVaultUI(container=self._container)
            exit_code = ui.exec()

        except Exception:
            logger.exception("Unhandled exception in main loop")
            exit_code = 1
        finally:
            self._running = False
            if self._shutdown is not None:
                self._shutdown.run()
            logger.info("SecureVault shutdown complete")

        return exit_code

    @property
    def is_running(self) -> bool:
        return self._running
