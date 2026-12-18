"""Facility rankings and within-hospital composition."""

import pytest

from transferiq.analytics.facilities import facility_profile, rank_facilities
from transferiq.models.filters import Scope

pytestmark = pytest.mark.unit


def test_unique_facility_ranks(ranked_model):
    rows = rank_facilities(ranked_model)
    assert rows.receiving_facility_id.tolist() == ["123456780", "123456789"]
    assert rows.facility_rank.tolist() == [1, 1]
    assert rows.reported_mdc_count.tolist() == [1, 2]
    assert rank_facilities(ranked_model, top_n=1).facility_share.item() == 0.5


def test_profile(ranked_model):
    profile = facility_profile(ranked_model, "123456789")
    assert profile.clinical_mix_share.tolist() == [0.5, 0.5]
    assert facility_profile(ranked_model, "123456789", Scope(("C",))).empty
    with pytest.raises(ValueError, match="Unknown"):
        facility_profile(ranked_model, "unpublished")
