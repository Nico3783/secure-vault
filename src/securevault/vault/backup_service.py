"""Backup service — delegates to vault.backup.BackupService for actual I/O."""

from __future__ import annotations

from pathlib import Path

from securevault.vault.backup import BackupService as _BackupService

__all__ = ["BackupServiceProxy"]


class BackupServiceProxy:
    """Thin proxy so startup can resolve a single 'backup_service' from DI."""

    def __init__(self, impl: _BackupService) -> None:
        self._impl = impl

    def create_backup(self, password: str | None = None) -> Path:
        return self._impl.create_backup(password)

    def list_backups(self) -> list[Path]:
        return self._impl.list_backups()

    def restore_backup(self, backup_path: Path, password: str | None = None) -> None:
        self._impl.restore_backup(backup_path, password)
