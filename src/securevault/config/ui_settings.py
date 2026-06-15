"""User interface configuration."""

from __future__ import annotations

from dataclasses import dataclass

from securevault.constants import WINDOW_MIN_WIDTH, WINDOW_MIN_HEIGHT


@dataclass
class UISettings:
    """UI preferences with secure defaults."""

    window_min_width: int = WINDOW_MIN_WIDTH
    window_min_height: int = WINDOW_MIN_HEIGHT
    theme: str = "dark"
    show_tray_icon: bool = True
    compact_mode: bool = False
