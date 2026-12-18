"""Verify the installed TransferIQ package and its runtime dependencies."""

import sys
import sysconfig
from importlib import import_module
from importlib.metadata import version
from pathlib import Path

import pytest

import transferiq

pytestmark = pytest.mark.smoke


def test_project_interpreter() -> None:
    """Check isolation and the Windows x64 runtime required for PyArrow."""
    assert sys.prefix != sys.base_prefix
    assert sys.version_info[:2] == (3, 12)
    if sys.platform == "win32":
        assert sysconfig.get_platform() == "win-amd64"


def test_local_package() -> None:
    """Confirm the editable installation resolves to this checkout."""
    root = Path(__file__).resolve().parents[1]
    assert Path(transferiq.__file__).resolve().parent == root / "src" / "transferiq"
    assert version("transferiq")


@pytest.mark.parametrize(
    "module_name", ["openpyxl", "pandas", "plotly", "pyarrow.lib", "streamlit"]
)
def test_runtime_import(module_name: str) -> None:
    """Load each runtime library, including the native Arrow extension."""
    assert import_module(module_name).__name__ == module_name
