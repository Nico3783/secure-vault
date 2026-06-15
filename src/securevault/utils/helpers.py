"""General helper utilities."""

from __future__ import annotations

import secrets
import string


def generate_id(length: int = 16) -> str:
    return secrets.token_hex(length)


def mask_string(s: str, visible_start: int = 2, visible_end: int = 2) -> str:
    if len(s) <= visible_start + visible_end:
        return "*" * len(s)
    return s[:visible_start] + "*" * (len(s) - visible_start - visible_end) + s[-visible_end:]


def truncate(s: str, max_len: int = 50, suffix: str = "...") -> str:
    if len(s) <= max_len:
        return s
    return s[: max_len - len(suffix)] + suffix


def is_valid_url(url: str) -> bool:
    return url.startswith(("http://", "https://"))
