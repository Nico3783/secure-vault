"""Entropy calculator for passwords."""

from __future__ import annotations

import math
import string


def calculate_entropy(password: str) -> float:
    """Calculate the Shannon entropy of *password* in bits.

    Uses character-class pool size × length formula:
        entropy = log2(pool_size ^ length)
    """
    if not password:
        return 0.0

    pool = 0
    if any(c in string.ascii_lowercase for c in password):
        pool += 26
    if any(c in string.ascii_uppercase for c in password):
        pool += 26
    if any(c in string.digits for c in password):
        pool += 10
    if any(c in string.punctuation for c in password):
        pool += len(string.punctuation)
    if pool == 0:
        pool = 256  # Extended / Unicode

    return len(password) * math.log2(pool)


def entropy_label(bits: float) -> str:
    """Return a human-readable label for an entropy value."""
    if bits < 28:
        return "Very Weak"
    if bits < 36:
        return "Weak"
    if bits < 60:
        return "Fair"
    if bits < 80:
        return "Strong"
    return "Very Strong"


def bits_to_crack_time(bits: float, guesses_per_second: float = 1e4) -> str:
    """Estimate crack time assuming offline hashing at *guesses_per_second*."""
    combinations = 2 ** bits
    seconds = combinations / guesses_per_second

    if seconds < 1:
        return "instant"
    if seconds < 60:
        return f"{seconds:.0f} seconds"
    if seconds < 3600:
        return f"{seconds / 60:.0f} minutes"
    if seconds < 86400:
        return f"{seconds / 3600:.0f} hours"
    if seconds < 31536000:
        return f"{seconds / 86400:.0f} days"
    years = seconds / 31536000
    if years < 1e6:
        return f"{years:.0f} years"
    return f"{years:.1e} years"
