"""Tests for XChaCha20-Poly1305 encryption service."""

from __future__ import annotations

import os

import pytest
from cryptography.exceptions import InvalidTag

from securevault.crypto.xchacha20.xchacha_service import XChaCha20Service, _hchacha20_block
from securevault.constants import XCHACHA20_KEY_BYTES, XCHACHA20_NONCE_BYTES


class TestHChaCha20:
    """Tests for the HChaCha20 subkey derivation."""

    def test_returns_32_bytes(self) -> None:
        key = os.urandom(XCHACHA20_KEY_BYTES)
        nonce = os.urandom(16)
        subkey = _hchacha20_block(key, nonce)
        assert len(subkey) == 32

    def test_deterministic(self) -> None:
        key = b"\x00" * 32
        nonce = b"\x00" * 16
        assert _hchacha20_block(key, nonce) == _hchacha20_block(key, nonce)

    def test_different_keys_produce_different_subkeys(self) -> None:
        nonce = os.urandom(16)
        k1 = os.urandom(XCHACHA20_KEY_BYTES)
        k2 = os.urandom(XCHACHA20_KEY_BYTES)
        assert _hchacha20_block(k1, nonce) != _hchacha20_block(k2, nonce)

    def test_different_nonces_produce_different_subkeys(self) -> None:
        key = os.urandom(XCHACHA20_KEY_BYTES)
        n1 = os.urandom(16)
        n2 = os.urandom(16)
        assert _hchacha20_block(key, n1) != _hchacha20_block(key, n2)


class TestXChaCha20EncryptDecrypt:
    """Round-trip and edge-case tests for XChaCha20Service."""

    def setup_method(self) -> None:
        self.key = os.urandom(XCHACHA20_KEY_BYTES)
        self.nonce = os.urandom(XCHACHA20_NONCE_BYTES)

    def test_round_trip_basic(self) -> None:
        plaintext = b"Hello, SecureVault!"
        ct = XChaCha20Service.encrypt(self.key, plaintext, self.nonce)
        pt = XChaCha20Service.decrypt(self.key, ct)
        assert pt == plaintext

    def test_round_trip_empty_plaintext(self) -> None:
        ct = XChaCha20Service.encrypt(self.key, b"", self.nonce)
        pt = XChaCha20Service.decrypt(self.key, ct)
        assert pt == b""

    def test_round_trip_large_payload(self) -> None:
        plaintext = os.urandom(1024 * 1024)  # 1 MB
        ct = XChaCha20Service.encrypt(self.key, plaintext, self.nonce)
        pt = XChaCha20Service.decrypt(self.key, ct)
        assert pt == plaintext

    def test_ciphertext_longer_than_plaintext(self) -> None:
        plaintext = b"test data"
        ct = XChaCha20Service.encrypt(self.key, plaintext, self.nonce)
        # nonce (24) + ciphertext (len(plaintext)) + tag (16) = len(plaintext) + 40
        assert len(ct) == len(plaintext) + XCHACHA20_NONCE_BYTES + 16

    def test_wrong_key_fails(self) -> None:
        plaintext = b"secret"
        ct = XChaCha20Service.encrypt(self.key, plaintext, self.nonce)
        wrong_key = os.urandom(XCHACHA20_KEY_BYTES)
        with pytest.raises(InvalidTag):
            XChaCha20Service.decrypt(wrong_key, ct)

    def test_tampered_ciphertext_fails(self) -> None:
        plaintext = b"secret"
        ct = XChaCha20Service.encrypt(self.key, plaintext, self.nonce)
        # Tamper with one byte of ciphertext
        tampered = bytearray(ct)
        tampered[-1] ^= 0xFF
        with pytest.raises(InvalidTag):
            XChaCha20Service.decrypt(self.key, bytes(tampered))

    def test_tampered_nonce_fails(self) -> None:
        plaintext = b"secret"
        ct = XChaCha20Service.encrypt(self.key, plaintext, self.nonce)
        # Tamper with nonce byte (first 24 bytes)
        tampered = bytearray(ct)
        tampered[0] ^= 0xFF
        with pytest.raises(InvalidTag):
            XChaCha20Service.decrypt(self.key, bytes(tampered))

    def test_wrong_key_length_raises(self) -> None:
        with pytest.raises(ValueError, match="Key must be"):
            XChaCha20Service.encrypt(b"\x00" * 16, b"test", self.nonce)

    def test_wrong_nonce_length_raises(self) -> None:
        with pytest.raises(ValueError, match="Nonce must be"):
            XChaCha20Service.encrypt(self.key, b"test", b"\x00" * 12)

    def test_data_too_short_raises(self) -> None:
        with pytest.raises(ValueError, match="Data too short"):
            XChaCha20Service.decrypt(self.key, b"\x00" * 5)

    def test_with_aad(self) -> None:
        aad = b"additional context"
        plaintext = b"authenticated data test"
        ct = XChaCha20Service.encrypt(self.key, plaintext, self.nonce, aad=aad)
        pt = XChaCha20Service.decrypt(self.key, ct, aad=aad)
        assert pt == plaintext

    def test_wrong_aad_fails(self) -> None:
        aad = b"correct context"
        plaintext = b"test"
        ct = XChaCha20Service.encrypt(self.key, plaintext, self.nonce, aad=aad)
        with pytest.raises(InvalidTag):
            XChaCha20Service.decrypt(self.key, ct, aad=b"wrong context")

    def test_unique_nonces_produce_different_ciphertexts(self) -> None:
        plaintext = b"same message"
        n1 = os.urandom(XCHACHA20_NONCE_BYTES)
        n2 = os.urandom(XCHACHA20_NONCE_BYTES)
        ct1 = XChaCha20Service.encrypt(self.key, plaintext, n1)
        ct2 = XChaCha20Service.encrypt(self.key, plaintext, n2)
        assert ct1 != ct2
