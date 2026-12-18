"""Check scope, status, precision and spreadsheet text protection."""

from io import BytesIO

import pandas as pd
import pytest

from transferiq.analytics.demand import clinical_demand
from transferiq.analytics.facilities import rank_facilities
from transferiq.models.filters import Scope
from transferiq.ui.exports import export_csv

pytestmark = pytest.mark.integration


def test_filtered_download(ranked_model):
    rows = clinical_demand(ranked_model, Scope(("B",)))
    content = export_csv(rows, population="B")
    df = pd.read_csv(BytesIO(content))
    assert df.mdc_description.tolist() == ["B"]
    assert df.share_denominator.item() == 100
    assert df.transfer_rate.item() == 0.04
    assert df.selection.item() == "B"
    assert "selection" not in rows


def test_disclosure_and_encoding(model):
    rows = model.demographics.copy()
    rows["label"] = ["  =2+1", "Café"]
    result = pd.read_csv(
        BytesIO(export_csv(rows, population="All")), keep_default_na=False
    )
    assert result.label.tolist() == ["'  =2+1", "Café"]
    assert result.transfer_count.tolist() == ["N/A", "0"]
    assert result.count_status.tolist() == ["suppressed", "reported_zero"]
    assert result.transfer_count_raw.iloc[0] == "Less than 11"


def test_facility_export(ranked_model):
    frame = rank_facilities(ranked_model, Scope(("A",)))
    result = pd.read_csv(BytesIO(export_csv(frame, population="A")), dtype=str)
    assert result.receiving_facility_id.tolist() == ["123456789"]
    assert result.reported_transfer_count.item() == "25"
    assert result.release_id.item() == "2021"
