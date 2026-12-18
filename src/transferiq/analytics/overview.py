"""Executive measures using independent clinical and published receiving populations."""

from dataclasses import dataclass

from transferiq.analytics.demand import clinical_demand
from transferiq.analytics.facilities import rank_facilities
from transferiq.models.datasets import AnalyticalModel
from transferiq.models.filters import ALL_MDCS, Scope


@dataclass(frozen=True)
class Overview:
    """The publication ratio compares two sources. It cannot establish completeness."""

    release: str
    scope: Scope
    transfer_count: int | None
    named_mdc_count: int | None
    leading_mdc: str | None
    top_three_share: float | None
    share_denominator: int | None
    reported_transfer_count: int | None
    reported_facility_count: int | None
    represented_mdc_count: int | None
    facility_publication_ratio: float | None


def executive_overview(model: AnalyticalModel, scope: Scope = ALL_MDCS) -> Overview:
    """Use scoped counts for publication ratios and statewide counts for contribution."""
    total = categories = denominator = published = facilities = represented = None
    leader = None
    top = None
    if model.demand is not None:
        demand = clinical_demand(model, scope)
        categories = len(demand)
        if categories:
            total = int(demand.transfer_count.sum())
            leader = str(demand.mdc_description.iloc[0])
            denominator = int(demand.share_denominator.iloc[0])
            if denominator:
                top = int(demand.transfer_count.head(3).sum()) / denominator
    if model.locations is not None:
        rows = rank_facilities(model, scope)
        represented = int(
            scope.select(model, model.locations).mdc_description.nunique()
        )
        if len(rows):
            facilities = len(rows)
            published = int(rows.reported_transfer_count.sum())
    ratio = published / total if total and published is not None else None
    return Overview(
        model.release,
        scope,
        total,
        categories,
        leader,
        top,
        denominator,
        published,
        facilities,
        represented,
        ratio,
    )
