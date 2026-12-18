"""Independent, release-specific clinical and operational acceptance checks."""

import pytest

from transferiq.analytics.data_quality import data_quality
from transferiq.analytics.demand import clinical_demand, pareto_prefix
from transferiq.analytics.demographics import compare_groups
from transferiq.analytics.facilities import rank_facilities
from transferiq.analytics.outcomes import clinical_outcomes
from transferiq.analytics.overview import executive_overview
from transferiq.models.filters import Scope

pytestmark = [pytest.mark.regression, pytest.mark.requires_source_data]


def test_model_and_publication(release_model):
    model = release_model
    assert [
        len(t)
        for t in (
            model.demand,
            model.demographics,
            model.locations,
            model.facility_dimension,
            model.outcomes,
            model.outcome_summary,
            model.mdc_dimension,
            model.clinical_summary,
        )
    ] == [25, 519, 343, 112, 75, 25, 25, 25]
    summary = model.clinical_summary
    assert summary.mdc_description.is_unique
    assert summary.transfer_count.sum() == 37439
    assert summary.reported_transfer_count.sum() == 22798
    assert summary.reported_transfer_count.isna().sum() == 11
    overview = executive_overview(model)
    assert overview.transfer_count == 37439
    assert overview.reported_facility_count == 112
    assert overview.represented_mdc_count == 14
    assert overview.facility_publication_ratio == pytest.approx(22798 / 37439)
    assert round(overview.facility_publication_ratio * 100, 1) == 60.9
    quality = data_quality(model)
    assert quality.suppressed_cells == 101
    assert quality.unreported_mdcs == 11
    assert quality.differences == {
        "Sex": 269,
        "Race": 270,
        "Language": 270,
        "Age": 270,
        "Payer": 270,
    }


def test_demand_and_facilities(release_model):
    rows = clinical_demand(release_model)
    assert rows.transfer_count.head(3).tolist() == [9468, 6887, 3914]
    assert round(executive_overview(release_model).top_three_share * 100, 1) == 54.1
    assert round(rows.transfer_rate.max() * 100, 2) == 13.35
    assert pareto_prefix(release_model) == 8
    assert rows.transfer_count.head(8).sum() == 31199
    assert round(rows.cumulative_transfer_share.iloc[7] * 100, 1) == 83.3
    assert rows.cumulative_transfer_share.is_monotonic_increasing
    assert rows.cumulative_transfer_share.iloc[-1] == 1
    leaders = rank_facilities(release_model, top_n=1)
    assert leaders.reported_transfer_count.item() == 1652
    assert leaders.share_denominator.item() == 22798
    subset = executive_overview(
        release_model, Scope(("Diseases & Disorders of the Circulatory System",))
    )
    assert subset.reported_facility_count == 76
    assert subset.reported_transfer_count == 7999


def test_published_outcomes(release_model):
    outcomes = clinical_outcomes(release_model)
    assert outcomes.transfer_count.sum() == 37439
    assert outcomes.inpatient_mortality_rate.max() == pytest.approx(0.197)
    assert outcomes.ama_rate.max() == pytest.approx(0.116)
    assert outcomes.median_length_of_stay.max() == 29
    assert (outcomes.inpatient_mortality_rate == 0).sum() == 2


def test_demographic_scopes(release_model):
    rows = compare_groups(release_model, "Sex", reference="Female")
    assert rows.transfer_count.sum() == 37708
    assert rows.gap_percentage_points.iloc[1] == pytest.approx(
        (0.0203555252 - 0.0126324258) * 100
    )
    age = compare_groups(
        release_model, "Age", mdc="Pregnancy, Childbirth & the Puerperium"
    )
    assert age.loc[age.subcategory == "65+", "count_status"].item() == "unavailable"
    for category, size in [("Payer", 5), ("Race", 6), ("Language", 3)]:
        result = compare_groups(release_model, category)
        assert len(result) == size
        assert result.transfer_count.sum() == 37709
