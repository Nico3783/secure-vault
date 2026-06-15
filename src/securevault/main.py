"""SecureVault application entry point.

This module provides the main entry point for launching the SecureVault
desktop password manager application.
"""

from __future__ import annotations

import logging
import sys

from securevault.core.application import SecureVaultApp
from securevault.constants import LOG_FORMAT, LOG_DATE_FORMAT, LOG_LEVEL


def main() -> int:
    """Initialize and run the SecureVault application.

    Returns:
        Exit code: 0 for success, non-zero for failure.
    """
    logging.basicConfig(
        level=getattr(logging, LOG_LEVEL, logging.INFO),
        format=LOG_FORMAT,
        datefmt=LOG_DATE_FORMAT,
        stream=sys.stderr,
    )
    logger = logging.getLogger(__name__)
    logger.info("SecureVault starting up")

    try:
        app = SecureVaultApp()
        return app.run()
    except KeyboardInterrupt:
        logger.info("Interrupted by user")
        return 0
    except Exception:
        logger.exception("Fatal error during startup")
        return 1


if __name__ == "__main__":
    sys.exit(main())
