"""Executive KPIs use distinct populations."""

import pytest

from transferiq.analytics.overview import executive_overview
from transferiq.models.filters import Scope

pytestmark = pytest.mark.unit


def test_independent_totals(ranked_model):
    result = executive_overview(ranked_model)
    assert result.transfer_count == 100
    assert result.named_mdc_count == 3
    assert result.leading_mdc == "A"
    assert result.reported_facility_count == 2
    assert result.represented_mdc_count == 2
    assert result.reported_transfer_count == 100


def test_scoped_ratio(ranked_model):
    result = executive_overview(ranked_model, Scope(("A",)))
    assert result.facility_publication_ratio == 25 / 40
    assert result.top_three_share == 0.4
    assert result.share_denominator == 100


def test_unreported(ranked_model):
    result = executive_overview(ranked_model, Scope(("C",)))
    assert result.transfer_count == 20
    assert result.reported_transfer_count is None
    assert result.reported_facility_count is None
    assert result.facility_publication_ratio is None
