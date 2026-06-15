"""Import service — delegates to import_export.ImportExportService."""

from __future__ import annotations

from pathlib import Path

from securevault.vault.import_export import ImportExportService as _IES

__all__ = ["ImportServiceProxy"]


class ImportServiceProxy:
    """Thin proxy so startup can resolve a single 'import_service' from DI."""

    def __init__(self, impl: _IES) -> None:
        self._impl = impl

    def import_json(self, path: Path) -> int:
        return self._impl.import_json(path)
