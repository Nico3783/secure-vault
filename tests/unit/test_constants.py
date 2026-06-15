"""Tests for application constants."""

from __future__ import annotations

from securevault.constants import (
    APP_NAME,
    APP_VERSION,
    ARGON2_MEMORY_COST,
    ARGON2_TIME_COST,
    ARGON2_PARALLELISM,
    ARGON2_SALT_BYTES,
    ARGON2_KEY_LENGTH,
    XCHACHA20_KEY_BYTES,
    XCHACHA20_NONCE_BYTES,
    XCHACHA20_TAG_BYTES,
    AES_GCM_KEY_BYTES,
    AES_GCM_NONCE_BYTES,
    AES_GCM_TAG_BYTES,
    SALT_BYTES,
    TOKEN_BYTES,
    MIN_PASSWORD_LENGTH,
    MAX_PASSWORD_LENGTH,
    PASSWORD_MIN_LENGTH,
    PASSWORD_MAX_LENGTH,
    PASSWORD_DEFAULT_LENGTH,
    SESSION_TIMEOUT_SECONDS,
    MAX_FAILED_LOGINS,
    CLIPBOARD_CLEAR_SECONDS,
    WINDOW_MIN_WIDTH,
    WINDOW_MIN_HEIGHT,
)


class TestAppConstants:
    """Validate constant values are sane."""

    def test_app_identity(self) -> None:
        assert APP_NAME == "SecureVault"
        assert APP_VERSION == "0.1.0"

    def test_argon2_params(self) -> None:
        assert ARGON2_MEMORY_COST == 65536  # 64 MB
        assert ARGON2_TIME_COST == 3
        assert ARGON2_PARALLELISM == 2
        assert ARGON2_SALT_BYTES == 16
        assert ARGON2_KEY_LENGTH == 32

    def test_xchacha20_params(self) -> None:
        assert XCHACHA20_KEY_BYTES == 32
        assert XCHACHA20_NONCE_BYTES == 24
        assert XCHACHA20_TAG_BYTES == 16

    def test_aes_gcm_params(self) -> None:
        assert AES_GCM_KEY_BYTES == 32
        assert AES_GCM_NONCE_BYTES == 12
        assert AES_GCM_TAG_BYTES == 16

    def test_password_length_aliases(self) -> None:
        assert PASSWORD_MIN_LENGTH == MIN_PASSWORD_LENGTH
        assert PASSWORD_MAX_LENGTH == MAX_PASSWORD_LENGTH
        assert PASSWORD_DEFAULT_LENGTH == 16

    def test_session_constants(self) -> None:
        assert SESSION_TIMEOUT_SECONDS == 900  # 15 min
        assert MAX_FAILED_LOGINS == 5
        assert CLIPBOARD_CLEAR_SECONDS == 30

    def test_ui_constants(self) -> None:
        assert WINDOW_MIN_WIDTH >= 800
        assert WINDOW_MIN_HEIGHT >= 600
