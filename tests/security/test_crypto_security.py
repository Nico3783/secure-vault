"""Security-focused tests for cryptographic operations."""

from __future__ import annotations

import os
import time

import pytest

from securevault.crypto.xchacha20.xchacha_service import XChaCha20Service
from securevault.crypto.argon2.argon2_service import Argon2Service
from securevault.crypto.random.csprng import CSPRNG
from securevault.constants import (
    XCHACHA20_KEY_BYTES,
    XCHACHA20_NONCE_BYTES,
    ARGON2_SALT_BYTES,
)


class TestCSPRNGSecurity:
    """Security properties of the CSPRNG."""

    def test_no_repeated_tokens(self) -> None:
        tokens = {CSPRNG.token_hex(16) for _ in range(1000)}
        assert len(tokens) == 1000  # No collisions

    def test_bytes_are_random(self) -> None:
        """Statistical test: bytes should have approximately uniform distribution."""
        counts = [0] * 256
        samples = 25600
        data = CSPRNG.token_bytes(samples)
        for byte in data:
            counts[byte] += 1
        # Each byte value should appear ~100 times; allow ±50
        for count in counts:
            assert 50 < count < 150, f"Byte distribution too skewed: {count}"


class TestXChaCha20Security:
    """Security properties of XChaCha20-Poly1305."""

    def test_non_reuse_safety(self) -> None:
        """Same key + same plaintext with different nonces → different ciphertexts."""
        key = os.urandom(XCHACHA20_KEY_BYTES)
        plaintext = b"highly sensitive data"
        cts = set()
        for _ in range(20):
            nonce = os.urandom(XCHACHA20_NONCE_BYTES)
            ct = XChaCha20Service.encrypt(key, plaintext, nonce)
            cts.add(ct)
        assert len(cts) == 20

    def test_tag_prevents_truncation(self) -> None:
        """Removing the tag should cause decryption to fail."""
        key = os.urandom(XCHACHA20_KEY_BYTES)
        nonce = os.urandom(XCHACHA20_NONCE_BYTES)
        ct = XChaCha20Service.encrypt(key, b"data", nonce)
        # Remove last 8 bytes (partial tag)
        truncated = ct[:-8]
        with pytest.raises(Exception):
            XChaCha20Service.decrypt(key, truncated)

    def test_aad_is_authenticated(self) -> None:
        """Changing AAD after encryption must fail decryption."""
        key = os.urandom(XCHACHA20_KEY_BYTES)
        nonce = os.urandom(XCHACHA20_NONCE_BYTES)
        ct = XChaCha20Service.encrypt(key, b"secret", nonce, aad=b"context-A")
        with pytest.raises(Exception):
            XChaCha20Service.decrypt(key, ct, aad=b"context-B")

    def test_timing_consistency(self) -> None:
        """Decryption timing should not depend on plaintext content."""
        key = os.urandom(XCHACHA20_KEY_BYTES)
        nonce = os.urandom(XCHACHA20_NONCE_BYTES)
        ct_short = XChaCha20Service.encrypt(key, b"a", nonce)
        nonce2 = os.urandom(XCHACHA20_NONCE_BYTES)
        ct_long = XChaCha20Service.encrypt(key, b"a" * 10000, nonce2)

        times_short = []
        times_long = []
        for _ in range(100):
            t0 = time.perf_counter()
            XChaCha20Service.decrypt(key, ct_short)
            times_short.append(time.perf_counter() - t0)

            t0 = time.perf_counter()
            XChaCha20Service.decrypt(key, ct_long)
            times_long.append(time.perf_counter() - t0)

        avg_short = sum(times_short) / len(times_short)
        avg_long = sum(times_long) / len(times_long)
        # Allow 10x variance (should be much closer in practice)
        assert avg_long < avg_short * 10, "Timing difference too large"


class TestArgon2Security:
    """Security properties of Argon2id key derivation."""

    def test_different_salts_produce_different_keys(self) -> None:
        service = Argon2Service()
        password = "master-password"
        keys = set()
        for _ in range(10):
            salt = os.urandom(ARGON2_SALT_BYTES)
            key = service.derive_key(password, salt)
            keys.add(key)
        assert len(keys) == 10

    def test_password_sensitivity(self) -> None:
        """Slightly different passwords should produce very different keys."""
        service = Argon2Service()
        salt = os.urandom(ARGON2_SALT_BYTES)
        k1 = service.derive_key("password", salt)
        k2 = service.derive_key("password!", salt)
        # Hamming distance should be high (keys should be very different)
        diff_bits = sum(
            bin(a ^ b).count("1") for a, b in zip(k1, k2)
        )
        assert diff_bits > 64, "Keys too similar for slightly different passwords"

    def test_deterministic_with_same_inputs(self) -> None:
        service = Argon2Service()
        salt = os.urandom(ARGON2_SALT_BYTES)
        k1 = service.derive_key("password", salt)
        k2 = service.derive_key("password", salt)
        assert k1 == k2
