"""Test failure handling without changing the published release."""

from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from transferiq.ingestion.sources import load_sources
from transferiq.transformation.analytical_model import build_model
from transferiq.ui import cache

pytestmark = pytest.mark.ui


def test_missing_release(monkeypatch, tmp_path):
    unavailable = build_model(load_sources(tmp_path))
    monkeypatch.setattr(cache, "current_model", lambda: unavailable)
    app = AppTest.from_file(
        str(Path(__file__).resolve().parents[2] / "app.py"), default_timeout=60
    ).run()
    assert not app.exception
    assert len(app.error) == 3
    assert app.warning
    assert not app.download_button
    app.switch_page("src/transferiq/pages/methodology.py").run()
    assert not app.exception
    assert app.metric[1].value == "N/A"
