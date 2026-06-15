"""Input validators."""

from __future__ import annotations

import re
from dataclasses import dataclass


@dataclass
class ValidationResult:
    valid: bool
    errors: list[str]

    @property
    def is_valid(self) -> bool:
        return self.valid


def validate_password(password: str, min_length: int = 8) -> ValidationResult:
    errors: list[str] = []
    if len(password) < min_length:
        errors.append(f"Password must be at least {min_length} characters")
    if not re.search(r"[A-Z]", password):
        errors.append("Password must contain an uppercase letter")
    if not re.search(r"[a-z]", password):
        errors.append("Password must contain a lowercase letter")
    if not re.search(r"\d", password):
        errors.append("Password must contain a digit")
    return ValidationResult(valid=len(errors) == 0, errors=errors)


def validate_email(email: str) -> ValidationResult:
    pattern = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
    valid = bool(re.match(pattern, email))
    return ValidationResult(valid=valid, errors=[] if valid else ["Invalid email format"])


def validate_url(url: str) -> ValidationResult:
    valid = bool(re.match(r"^https?://", url))
    return ValidationResult(valid=valid, errors=[] if valid else ["URL must start with http:// or https://"])


def validate_username(username: str) -> ValidationResult:
    errors: list[str] = []
    if len(username) < 1:
        errors.append("Username must not be empty")
    if len(username) > 255:
        errors.append("Username is too long")
    return ValidationResult(valid=len(errors) == 0, errors=errors)


def validate_title(title: str) -> ValidationResult:
    errors: list[str] = []
    if not title.strip():
        errors.append("Title must not be empty")
    if len(title) > 200:
        errors.append("Title is too long (max 200 characters)")
    return ValidationResult(valid=len(errors) == 0, errors=errors)
