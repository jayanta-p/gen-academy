"""Preserve absent groups without inferring missing counts."""

import pytest

from transferiq.analytics.demographics import compare_groups

pytestmark = pytest.mark.unit


def test_missing_reference(model):
    rows = compare_groups(model, "Sex", mdc="A", reference="Male")
    assert rows.gap_percentage_points.isna().all()
    assert rows.count_status.tolist() == ["suppressed", "unavailable"]
    assert rows.transfer_rate.iloc[0] == 0.05
    assert rows.transfer_count.isna().all()


@pytest.mark.parametrize(
    ("dimension", "reference"), [("Age", "Female"), ("Age and Sex", None)]
)
def test_unsupported_combination(model, dimension, reference):
    message = "Reference must belong" if reference else "Select one demographic"
    with pytest.raises(ValueError, match=message):
        compare_groups(model, dimension, reference=reference)
