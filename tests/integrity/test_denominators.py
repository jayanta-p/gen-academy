"""Absence and zero must not manufacture a percentage."""

import pytest

from transferiq.analytics.demand import clinical_demand, pareto_prefix
from transferiq.analytics.overview import executive_overview
from transferiq.models.filters import Scope

pytestmark = pytest.mark.integrity


def test_zero_denominator(model):
    model.demand["transfer_count"] = 0
    rows = clinical_demand(model)
    assert rows.transfer_share.isna().all()
    assert rows.cumulative_transfer_share.isna().all()
    assert pareto_prefix(model) is None
    assert executive_overview(model).facility_publication_ratio is None


def test_empty_selection(model):
    result = executive_overview(model, Scope(()))
    assert result.transfer_count is None
    assert result.top_three_share is None
    assert result.reported_transfer_count is None


def test_fixed_share(ranked_model):
    rows = clinical_demand(ranked_model, Scope(("A", "C")), top_n=1)
    assert rows.transfer_share.item() == 0.4
    assert rows.share_denominator.item() == 100
