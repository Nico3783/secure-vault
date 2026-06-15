"""Root conftest.py for SecureVault test suite."""

from __future__ import annotations

import os
import tempfile
from pathlib import Path
from typing import Generator

import pytest


@pytest.fixture(scope="session")
def tmp_data_dir() -> Generator[Path, None, None]:
    """Provide a temporary data directory for the test session."""
    with tempfile.TemporaryDirectory(prefix="securevault_test_") as tmpdir:
        path = Path(tmpdir)
        yield path


@pytest.fixture(autouse=True)
def _isolated_env(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Isolate each test in its own temporary directory."""
    monkeypatch.setenv("SECUREVAULT_DATA_DIR", str(tmp_path))
    monkeypatch.setenv("SECUREVAULT_LOG_LEVEL", "DEBUG")


@pytest.fixture
def sample_password() -> str:
    """Return a strong test password."""
    return "T3st!P@ssw0rd#2024"


@pytest.fixture
def weak_password() -> str:
    """Return a weak test password."""
    return "password"


@pytest.fixture
def strong_password() -> str:
    """Return a very strong test password."""
    return "xK9!mZ2$vL7@nQ4#bW8&jR5"
