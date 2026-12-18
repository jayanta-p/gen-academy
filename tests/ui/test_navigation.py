"""Navigation should keep methodology independent of clinical selections."""

from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

pytestmark = [pytest.mark.ui, pytest.mark.requires_source_data]


def test_switch_pages():
    app = AppTest.from_file(
        str(Path(__file__).resolve().parents[2] / "app.py"), default_timeout=60
    ).run()
    assert len(app.page_link) == 2
    app.radio[0].set_value("Select categories").run()
    app.switch_page("src/transferiq/pages/methodology.py").run()
    assert not app.exception
    assert app.title[0].value == "Data Quality & Methodology"
    assert [m.value for m in app.metric] == [
        "3",
        "962",
        "101",
        "26",
        "11",
        "0",
        "37,439",
    ]
    assert "270" in set(app.dataframe[0].value["Difference from named MDCs"])
    app.switch_page("src/transferiq/pages/executive_overview.py").run()
    assert not app.exception
    assert app.title[0].value == "Executive Overview"
