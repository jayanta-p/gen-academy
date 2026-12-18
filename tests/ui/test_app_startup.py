"""AppTest smoke checks against the original release."""

from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

pytestmark = [pytest.mark.ui, pytest.mark.smoke, pytest.mark.requires_source_data]
APP = Path(__file__).resolve().parents[2] / "app.py"


def test_executive_overview():
    app = AppTest.from_file(str(APP), default_timeout=60).run()
    assert not app.exception
    assert app.title[0].value == "Executive Overview"
    assert {m.label: m.value for m in app.metric} == {
        "Published MDC transfers": "37,439",
        "Clinical categories": "25",
        "Top three contribution": "54.1%",
        "Receiving facilities": "112",
        "Published facility transfers": "22,798",
        "Facility publication ratio": "60.9%",
    }
    assert len(app.get("plotly_chart")) == 4
    assert len(app.download_button) == 2
