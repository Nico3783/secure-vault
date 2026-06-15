"""Vault data layer — credentials, categories, search, import/export."""

from securevault.vault.credential import Credential
from securevault.vault.credential_repository import CredentialRepository
from securevault.vault.credential_service import CredentialService
from securevault.vault.categories import Category, CategoryRepository
from securevault.vault.category_service import CategoryService
from securevault.vault.search import SearchFilters, SearchService
from securevault.vault.search_service import SearchServiceProxy
from securevault.vault.backup import BackupService
from securevault.vault.backup_service import BackupServiceProxy
from securevault.vault.import_export import ImportExportService
from securevault.vault.import_service import ImportServiceProxy
from securevault.vault.export_service import ExportServiceProxy
from securevault.vault.vault_service import VaultService

__all__ = [
    "Credential",
    "CredentialRepository",
    "CredentialService",
    "Category",
    "CategoryRepository",
    "CategoryService",
    "SearchFilters",
    "SearchService",
    "SearchServiceProxy",
    "BackupService",
    "BackupServiceProxy",
    "ImportExportService",
    "ImportServiceProxy",
    "ExportServiceProxy",
    "VaultService",
]
