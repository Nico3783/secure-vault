"""Tests for password strength checker."""

from __future__ import annotations

from securevault.tools.strength_checker import StrengthChecker, StrengthResult


class TestStrengthChecker:
    """Tests for StrengthChecker."""

    def setup_method(self) -> None:
        self.checker = StrengthChecker()

    def test_empty_password(self) -> None:
        result = self.checker.check("")
        assert result.score == 0
        assert result.entropy == 0.0
        assert result.is_strong is False
        assert result.label == "Very Weak"

    def test_weak_password(self) -> None:
        result = self.checker.check("123456")
        assert result.score <= 1
        assert result.is_strong is False

    def test_strong_password(self) -> None:
        result = self.checker.check("Tr0ub4dor&3correcthorsebatterystaple!")
        assert result.score >= 3
        assert result.is_strong is True

    def test_very_strong_password(self) -> None:
        result = self.checker.check("X9f#kL2$mN8pQ4rT6wY1zA3cE5gH7jB0")
        assert result.score == 4
        assert result.is_strong is True

    def test_label_mapping(self) -> None:
        result = self.checker.check("")
        assert result.label == "Very Weak"

    def test_custom_min_score(self) -> None:
        checker = StrengthChecker(min_score=5)
        result = checker.check("Tr0ub4dor&3correcthorsebatterystaple!")
        # score 4 < min_score 5
        assert result.is_strong is False

    def test_user_inputs(self) -> None:
        result = self.checker.check("johndoe123", user_inputs=["johndoe", "john"])
        assert result.score <= 2

    def test_feedback_populated(self) -> None:
        result = self.checker.check("password")
        assert result.feedback  # Should have some feedback

    def test_crack_time_populated(self) -> None:
        result = self.checker.check("abc123")
        assert result.crack_time  # Should have crack time estimate

    def test_entropy_positive_for_nonempty(self) -> None:
        result = self.checker.check("hello world")
        assert result.entropy > 0
