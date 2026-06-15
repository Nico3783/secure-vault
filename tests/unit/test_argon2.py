"""Tests for Argon2id key derivation service."""

from __future__ import annotations

import os

import pytest

from securevault.crypto.argon2.argon2_service import Argon2Service, Argon2Params
from securevault.constants import (
    ARGON2_MEMORY_COST,
    ARGON2_TIME_COST,
    ARGON2_PARALLELISM,
    ARGON2_SALT_BYTES,
    ARGON2_KEY_LENGTH,
)


class TestArgon2Params:
    """Tests for Argon2Params dataclass."""

    def test_to_json_round_trip(self) -> None:
        params = Argon2Params(
            memory_cost=65536, time_cost=3,
            parallelism=2, salt_bytes=16, key_length=32,
        )
        json_str = params.to_json()
        restored = Argon2Params.from_json(json_str)
        assert restored == params

    def test_frozen(self) -> None:
        params = Argon2Params(
            memory_cost=65536, time_cost=3,
            parallelism=2, salt_bytes=16, key_length=32,
        )
        with pytest.raises(AttributeError):
            params.time_cost = 5  # type: ignore[misc]


class TestArgon2DeriveKey:
    """Tests for Argon2Service key derivation."""

    def setup_method(self) -> None:
        self.service = Argon2Service()
        self.salt = os.urandom(ARGON2_SALT_BYTES)

    def test_derives_32_byte_key(self) -> None:
        key = self.service.derive_key("master-password", self.salt)
        assert len(key) == ARGON2_KEY_LENGTH

    def test_deterministic(self) -> None:
        k1 = self.service.derive_key("password", self.salt)
        k2 = self.service.derive_key("password", self.salt)
        assert k1 == k2

    def test_different_passwords_different_keys(self) -> None:
        k1 = self.service.derive_key("password1", self.salt)
        k2 = self.service.derive_key("password2", self.salt)
        assert k1 != k2

    def test_different_salts_different_keys(self) -> None:
        salt2 = os.urandom(ARGON2_SALT_BYTES)
        k1 = self.service.derive_key("password", self.salt)
        k2 = self.service.derive_key("password", salt2)
        assert k1 != k2

    def test_empty_password_raises(self) -> None:
        with pytest.raises(ValueError, match="Password must not be empty"):
            self.service.derive_key("", self.salt)

    def test_short_salt_raises(self) -> None:
        with pytest.raises(ValueError, match="Salt must be at least 16 bytes"):
            self.service.derive_key("password", b"\x00" * 8)

    def test_custom_params(self) -> None:
        params = Argon2Params(
            memory_cost=32768, time_cost=2,
            parallelism=1, salt_bytes=16, key_length=32,
        )
        key = self.service.derive_key("password", self.salt, params=params)
        assert len(key) == 32

    def test_default_params_match_constants(self) -> None:
        p = self.service.params
        assert p.memory_cost == ARGON2_MEMORY_COST
        assert p.time_cost == ARGON2_TIME_COST
        assert p.parallelism == ARGON2_PARALLELISM
        assert p.salt_bytes == ARGON2_SALT_BYTES
        assert p.key_length == ARGON2_KEY_LENGTH

    def test_unicode_password(self) -> None:
        key = self.service.derive_key("pässwörd_日本語", self.salt)
        assert len(key) == ARGON2_KEY_LENGTH
