"""Exercise filters and ensure top-N never changes the analytical denominator."""

from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

pytestmark = [pytest.mark.ui, pytest.mark.requires_source_data]


def test_filter_reset_and_empty():
    app = AppTest.from_file(
        str(Path(__file__).resolve().parents[2] / "app.py"), default_timeout=60
    ).run()
    app.selectbox[0].select(5).run()
    assert app.metric[0].value == "37,439"
    assert len(app.dataframe[0].value) == 25
    app.radio[0].set_value("Select categories").run()
    assert not app.metric
    assert not app.download_button
    assert "Select one" in app.info[0].value
    app.multiselect[0].select("Diseases & Disorders of the Circulatory System").run()
    assert [m.value for m in app.metric] == [
        "9,468",
        "1",
        "25.3%",
        "76",
        "7,999",
        "84.5%",
    ]
    assert len(app.dataframe[0].value) == 1
    app.button[0].click().run()
    assert not app.exception
    assert app.metric[0].value == "37,439"
    assert app.selectbox[0].value == 10


def test_unpublished_facility_activity():
    app = AppTest.from_file(
        str(Path(__file__).resolve().parents[2] / "app.py"), default_timeout=60
    ).run()
    app.radio[0].set_value("Select categories").run()
    app.multiselect[0].select("Burns").run()
    assert not app.exception
    assert app.metric[0].value == "33"
    assert [m.value for m in app.metric[3:]] == ["N/A"] * 3
    assert len(app.download_button) == 1
