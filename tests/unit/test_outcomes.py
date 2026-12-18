"""Percentages and durations require different units."""

import pytest

from transferiq.analytics.outcomes import clinical_outcomes
from transferiq.models.datasets import UnavailableError

pytestmark = pytest.mark.unit


def test_units(model):
    row = clinical_outcomes(model).iloc[0]
    assert row.median_length_of_stay == 5.5
    assert row.ama_rate == pytest.approx(0.055)
    assert row.inpatient_mortality_rate == pytest.approx(0.055)
    assert row.transfer_count == 40
    assert set(model.outcomes.outcome_unit) == {"days", "proportion"}
    assert set(model.outcomes.outcome_value_raw) == {5.5}


def test_unavailable_outcomes(ranked_model):
    with pytest.raises(UnavailableError):
        clinical_outcomes(ranked_model)
