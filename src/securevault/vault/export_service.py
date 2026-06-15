"""Export service — delegates to import_export.ImportExportService."""

from __future__ import annotations

from pathlib import Path

from securevault.vault.import_export import ImportExportService as _IES

__all__ = ["ExportServiceProxy"]


class ExportServiceProxy:
    """Thin proxy so startup can resolve a single 'export_service' from DI."""

    def __init__(self, impl: _IES) -> None:
        self._impl = impl

    def export_json(self, path: Path) -> int:
        return self._impl.export_json(path)

    def export_csv(self, path: Path) -> int:
        return self._impl.export_csv(path)
