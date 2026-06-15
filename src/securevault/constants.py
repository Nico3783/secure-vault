"""SecureVault application-wide constants.

This module defines constants used across the application. All values here
are approved defaults that must not be changed without explicit justification.
"""

from __future__ import annotations

import os
from pathlib import Path

# Application Identity 
APP_NAME: str = "SecureVault"
APP_VERSION: str = "0.1.0"
APP_AUTHOR: str = "Ogundana Oluwaseyifunmi Daniel"

# Paths 
BASE_DIR: Path = Path(os.environ.get("SECUREVAULT_DATA_DIR", Path.home() / ".securevault"))
DB_DIR: Path = BASE_DIR / "data"
DB_FILE: Path = DB_DIR / "vault.db"
BACKUP_DIR: Path = BASE_DIR / "backups"
LOG_DIR: Path = BASE_DIR / "logs"
CONFIG_FILE: Path = BASE_DIR / "config.json"

# Cryptographic Constants 
# Argon2id parameters (memory-hard KDF)
ARGON2_MEMORY_COST: int = 65536  # 64 MB in KiB
ARGON2_TIME_COST: int = 3        # iterations
ARGON2_PARALLELISM: int = 2
ARGON2_SALT_BYTES: int = 16
ARGON2_KEY_LENGTH: int = 32

# XChaCha20-Poly1305 (primary encryption)
XCHACHA20_NONCE_BYTES: int = 24
XCHACHA20_KEY_BYTES: int = 32
XCHACHA20_TAG_BYTES: int = 16

# AES-256-GCM (secondary encryption)
AES_GCM_NONCE_BYTES: int = 12
AES_GCM_KEY_BYTES: int = 32
AES_GCM_TAG_BYTES: int = 16

# General
SALT_BYTES: int = 16
TOKEN_BYTES: int = 32
MIN_PASSWORD_LENGTH: int = 8
MAX_PASSWORD_LENGTH: int = 128

# Password generation aliases (used by tools.password_generator)
PASSWORD_MIN_LENGTH: int = MIN_PASSWORD_LENGTH
PASSWORD_MAX_LENGTH: int = MAX_PASSWORD_LENGTH
PASSWORD_DEFAULT_LENGTH: int = 16

# Session Constants 
SESSION_TIMEOUT_SECONDS: int = 900       # 15 minutes
MAX_FAILED_LOGINS: int = 5
LOCKOUT_DURATION_SECONDS: int = 300      # 5 minutes
CLIPBOARD_CLEAR_SECONDS: int = 30

# UI Constants 
WINDOW_MIN_WIDTH: int = 1024
WINDOW_MIN_HEIGHT: int = 768
DASHBOARD_TITLE: str = "SecureVault — Password Manager"
LOGIN_TITLE: str = "SecureVault — Login"

# Database Constants 
DB_PRAGMA_FOREIGN_KEYS: str = "PRAGMA foreign_keys = ON"
DB_PRAGMA_JOURNAL_MODE: str = "PRAGMA journal_mode = WAL"
DB_PRAGMA_BUSY_TIMEOUT: str = "PRAGMA busy_timeout = 5000"

# Logging 
LOG_FORMAT: str = "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s"
LOG_DATE_FORMAT: str = "%Y-%m-%d %H:%M:%S"
LOG_LEVEL: str = "INFO"
