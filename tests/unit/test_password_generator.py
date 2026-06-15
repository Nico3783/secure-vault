"""Tests for password generator."""

from __future__ import annotations

import string

import pytest

from securevault.tools.password_generator import PasswordGenerator, LOWERCASE, UPPERCASE, DIGITS, SYMBOLS
from securevault.constants import PASSWORD_MIN_LENGTH, PASSWORD_MAX_LENGTH, PASSWORD_DEFAULT_LENGTH


class TestPasswordGenerator:
    """Tests for PasswordGenerator.generate()."""

    def setup_method(self) -> None:
        self.gen = PasswordGenerator()

    def test_default_length(self) -> None:
        pw = self.gen.generate()
        assert len(pw) == PASSWORD_DEFAULT_LENGTH

    def test_custom_length(self) -> None:
        pw = self.gen.generate(length=32)
        assert len(pw) == 32

    def test_min_length(self) -> None:
        pw = self.gen.generate(length=PASSWORD_MIN_LENGTH)
        assert len(pw) == PASSWORD_MIN_LENGTH

    def test_max_length(self) -> None:
        pw = self.gen.generate(length=PASSWORD_MAX_LENGTH)
        assert len(pw) == PASSWORD_MAX_LENGTH

    def test_below_min_length_raises(self) -> None:
        with pytest.raises(ValueError, match="at least"):
            self.gen.generate(length=PASSWORD_MIN_LENGTH - 1)

    def test_above_max_length_raises(self) -> None:
        with pytest.raises(ValueError, match="at most"):
            self.gen.generate(length=PASSWORD_MAX_LENGTH + 1)

    def test_contains_uppercase(self) -> None:
        pw = self.gen.generate(length=100, use_uppercase=True)
        assert any(c in UPPERCASE for c in pw)

    def test_contains_digits(self) -> None:
        pw = self.gen.generate(length=100, use_digits=True)
        assert any(c in DIGITS for c in pw)

    def test_contains_symbols(self) -> None:
        pw = self.gen.generate(length=100, use_symbols=True)
        assert any(c in SYMBOLS for c in pw)

    def test_lowercase_only(self) -> None:
        pw = self.gen.generate(
            length=20, use_uppercase=False,
            use_digits=False, use_symbols=False,
        )
        assert all(c in LOWERCASE for c in pw)

    def test_exclude_chars(self) -> None:
        excluded = "abc123"
        pw = self.gen.generate(length=50, exclude_chars=excluded)
        assert all(c not in excluded for c in pw)

    def test_empty_charset_raises(self) -> None:
        with pytest.raises(ValueError, match="Character set is empty"):
            self.gen.generate(
                length=20, use_uppercase=False,
                use_digits=False, use_symbols=False,
                exclude_chars=LOWERCASE,
            )

    def test_unique_passwords(self) -> None:
        passwords = {self.gen.generate() for _ in range(20)}
        assert len(passwords) == 20

    def test_is_alphanumeric_and_symbols(self) -> None:
        valid = set(LOWERCASE + UPPERCASE + DIGITS + SYMBOLS)
        pw = self.gen.generate(length=64)
        assert all(c in valid for c in pw)


class TestPassphraseGenerator:
    """Tests for PasswordGenerator.generate_passphrase()."""

    def setup_method(self) -> None:
        self.gen = PasswordGenerator()

    def test_default_word_count(self) -> None:
        phrase = self.gen.generate_passphrase()
        words = phrase.split("-")
        assert len(words) == 4

    def test_custom_word_count(self) -> None:
        phrase = self.gen.generate_passphrase(word_count=6)
        words = phrase.split("-")
        assert len(words) == 6

    def test_custom_separator(self) -> None:
        phrase = self.gen.generate_passphrase(separator=" ")
        assert " " in phrase

    def test_capitalised(self) -> None:
        phrase = self.gen.generate_passphrase(capitalise=True)
        for word in phrase.split("-"):
            assert word[0].isupper()

    def test_not_capitalised(self) -> None:
        phrase = self.gen.generate_passphrase(capitalise=False)
        for word in phrase.split("-"):
            assert word[0].islower()
