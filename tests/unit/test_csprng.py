"""Tests for CSPRNG (Cryptographically Secure PRNG)."""

from __future__ import annotations

import pytest

from securevault.crypto.random.csprng import CSPRNG


class TestCSPRNG:
    """Tests for CSPRNG utility class."""

    def test_token_bytes_length(self) -> None:
        assert len(CSPRNG.token_bytes(32)) == 32

    def test_token_bytes_unique(self) -> None:
        t1 = CSPRNG.token_bytes(32)
        t2 = CSPRNG.token_bytes(32)
        assert t1 != t2

    def test_token_bytes_zero_raises(self) -> None:
        with pytest.raises(ValueError, match="nbytes must be positive"):
            CSPRNG.token_bytes(0)

    def test_token_hex_length(self) -> None:
        hex_str = CSPRNG.token_hex(16)
        assert len(hex_str) == 32  # 16 bytes = 32 hex chars

    def test_token_hex_unique(self) -> None:
        h1 = CSPRNG.token_hex(16)
        h2 = CSPRNG.token_hex(16)
        assert h1 != h2

    def test_token_hex_zero_raises(self) -> None:
        with pytest.raises(ValueError, match="nbytes must be positive"):
            CSPRNG.token_hex(0)

    def test_randbelow_range(self) -> None:
        for _ in range(100):
            val = CSPRNG.randbelow(10)
            assert 0 <= val < 10

    def test_randbelow_one_always_zero(self) -> None:
        assert CSPRNG.randbelow(1) == 0

    def test_randbelow_zero_raises(self) -> None:
        with pytest.raises(ValueError, match="upper must be positive"):
            CSPRNG.randbelow(0)

    def test_choice_returns_element(self) -> None:
        seq = [1, 2, 3, 4, 5]
        for _ in range(50):
            assert CSPRNG.choice(seq) in seq

    def test_choice_string(self) -> None:
        chars = "abc"
        for _ in range(50):
            assert CSPRNG.choice(chars) in chars

    def test_choice_empty_raises(self) -> None:
        with pytest.raises(ValueError, match="sequence must not be empty"):
            CSPRNG.choice([])

    def test_randomness_distribution(self) -> None:
        """Basic statistical test — each bucket should get ~10% of 1000 samples."""
        counts = [0] * 10
        for _ in range(1000):
            counts[CSPRNG.randbelow(10)] += 1
        for count in counts:
            assert 50 < count < 200  # Very loose bounds
