"""Exercise exact thresholds, competitions and display limits."""

import pytest

from transferiq.analytics.demand import clinical_demand, pareto_prefix
from transferiq.models.filters import Scope

pytestmark = pytest.mark.unit


def test_rank_ties(ranked_model):
    rows = clinical_demand(ranked_model)
    assert rows.mdc_description.tolist() == ["A", "B", "C"]
    assert rows.transfer_volume_rank.tolist() == [1, 1, 3]
    assert rows.transfer_rate_rank.tolist() == [2, 1, 3]
    assert rows.cumulative_transfer_share.tolist() == [0.4, 0.8, 1]
    assert clinical_demand(ranked_model, top_n=1).attrs["cutoff_tie"]
    assert pareto_prefix(ranked_model) == 2
    assert pareto_prefix(ranked_model, threshold=1) == 3
    assert pareto_prefix(ranked_model, Scope(("B",))) is None


@pytest.mark.parametrize("limit", [0, -1, True, 1.5])
def test_reject_bad_limit(model, limit):
    with pytest.raises(ValueError, match="top_n"):
        clinical_demand(model, top_n=limit)


def test_reject_bad_threshold(model):
    with pytest.raises(ValueError, match="threshold"):
        pareto_prefix(model, threshold=0)


def test_unknown_mdc(model):
    with pytest.raises(ValueError, match="named"):
        clinical_demand(model, Scope(("Overall",)))
