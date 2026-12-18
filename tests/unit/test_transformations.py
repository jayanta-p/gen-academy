"""Canonical views retain source meaning."""

import pandas as pd
import pytest

from transferiq.config.settings import Source
from transferiq.transformation.encounters import transform_encounters
from transferiq.transformation.locations import transform_locations
from transferiq.validation.schemas import SCHEMAS

pytestmark = pytest.mark.unit


def test_count_states():
    raw = pd.DataFrame(
        [["Age", "65+", "A", 0.025, count] for count in [12, 0, "Less than 11", None]],
        columns=SCHEMAS[Source.ENCOUNTERS].columns,
    )
    before = raw.copy()
    _, rows = transform_encounters(raw, "test")
    pd.testing.assert_frame_equal(raw, before)
    assert rows.count_status.tolist() == [
        "reported",
        "reported_zero",
        "suppressed",
        "missing",
    ]
    assert rows.is_suppressed.tolist() == [False, False, True, False]
    assert rows.transfer_count.isna().tolist() == [False, False, True, True]
    assert str(rows.transfer_count.dtype) == "Int64"
    assert rows.transfer_count_raw.iloc[2] == "Less than 11"
    assert rows.transfer_rate.iloc[2] == 0.025


def test_ids_preserve_zero_prefix():
    frame = pd.DataFrame(
        [["012345678", "Example", "A", 25]], columns=SCHEMAS[Source.LOCATIONS].columns
    )
    assert (
        transform_locations(frame, "test").receiving_facility_id.item() == "012345678"
    )


def test_dimensions(model):
    assert len(model.demographic_dimension) == 21
    assert model.demographic_dimension.subcategory.eq("Other/Unknown").sum() == 2
    assert model.facility_dimension.receiving_facility_id.item() == "123456789"
    assert model.mdc_dimension.mdc_description.tolist() == ["A"]
