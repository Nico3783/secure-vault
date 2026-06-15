"""Settings service — delegates to ConfigurationService for typed settings access."""

from __future__ import annotations

from securevault.services.configuration_service import ConfigurationService
from securevault.config.settings import Settings

__all__ = ["SettingsService"]


class SettingsService:
    """Thin wrapper that provides typed access to individual settings."""

    def __init__(self, config_service: ConfigurationService) -> None:
        self._config = config_service

    def get_settings(self) -> Settings:
        return self._config.load()

    def update_theme(self, theme: str) -> None:
        settings = self._config.load()
        settings.ui.theme = theme
        self._config.save(settings)

    def update_auto_lock(self, seconds: int) -> None:
        settings = self._config.load()
        settings.security.session_timeout_seconds = seconds
        self._config.save(settings)

    def update_copy_clear(self, seconds: int) -> None:
        settings = self._config.load()
        settings.security.clipboard_clear_seconds = seconds
        self._config.save(settings)
