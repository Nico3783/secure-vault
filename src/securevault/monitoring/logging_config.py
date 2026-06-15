"""Structured logging configuration for SecureVault."""

from __future__ import annotations

import json
import logging
import sys
from datetime import datetime, timezone
from pathlib import Path


class JsonFormatter(logging.Formatter):
    """Outputs log records as single-line JSON objects."""

    def format(self, record: logging.LogRecord) -> str:
        log_entry = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }
        if record.exc_info and record.exc_info[1]:
            log_entry["exception"] = str(record.exc_info[1])
        return json.dumps(log_entry)


def setup_logging(log_dir: Path, level: int = logging.INFO) -> None:
    """Configure root logger with file + console handlers."""
    log_dir.mkdir(parents=True, exist_ok=True)

    root = logging.getLogger()
    root.setLevel(level)

    # Clear existing handlers
    root.handlers.clear()

    # Console handler
    console = logging.StreamHandler(sys.stdout)
    console.setFormatter(JsonFormatter())
    root.addHandler(console)

    # File handler
    log_file = log_dir / "securevault.log"
    file_handler = logging.FileHandler(log_file, encoding="utf-8")
    file_handler.setFormatter(JsonFormatter())
    root.addHandler(file_handler)

    # Security-specific log
    security_logger = logging.getLogger("securevault.security")
    sec_file = log_dir / "security.log"
    sec_handler = logging.FileHandler(sec_file, encoding="utf-8")
    sec_handler.setFormatter(JsonFormatter())
    sec_handler.setLevel(logging.WARNING)
    security_logger.addHandler(sec_handler)

    logging.info("Logging initialised (level=%s, dir=%s)", logging.getLevelName(level), log_dir)
