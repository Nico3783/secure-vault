"""Password strength checker using zxcvbn."""

from __future__ import annotations

import logging
from dataclasses import dataclass

import zxcvbn

logger = logging.getLogger(__name__)


@dataclass
class StrengthResult:
    """Result of a password strength evaluation."""

    score: int            # 0-4 (zxcvbn scale)
    entropy: float        # Estimated bits of entropy
    crack_time: str       # Human-readable crack time
    feedback: str         # Suggested improvements
    is_strong: bool       # True if score >= 3

    @property
    def label(self) -> str:
        return ["Very Weak", "Weak", "Fair", "Strong", "Very Strong"][self.score]


class StrengthChecker:
    """Evaluates password strength using zxcvbn."""

    def __init__(self, min_score: int = 3) -> None:
        self._min_score = min_score

    def check(self, password: str, user_inputs: list[str] | None = None) -> StrengthResult:
        """Evaluate the strength of *password*."""
        if not password:
            return StrengthResult(
                score=0, entropy=0.0, crack_time="instant",
                feedback="Password is empty", is_strong=False,
            )

        result = zxcvbn.zxcvbn(password, user_inputs=user_inputs or [])

        feedback_parts: list[str] = []
        if result.get("feedback"):
            fb = result["feedback"]
            if fb.get("warning"):
                feedback_parts.append(fb["warning"])
            if fb.get("suggestions"):
                feedback_parts.extend(fb["suggestions"])

        score = result["score"]
        entropy = result.get("guesses_log10", 0) * 3.321928  # log10 → bits

        crack_time = result["crack_times_display"]["offline_slow_hashing_1e4_per_second"]

        return StrengthResult(
            score=score,
            entropy=entropy,
            crack_time=str(crack_time),
            feedback="; ".join(feedback_parts) if feedback_parts else "No issues found",
            is_strong=score >= self._min_score,
        )
