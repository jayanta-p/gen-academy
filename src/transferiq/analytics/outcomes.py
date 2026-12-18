"""Unadjusted MDC outcomes (KPI-013 through KPI-015)."""

from pandas import DataFrame  # type: ignore[import-untyped]

from transferiq.models.datasets import AnalyticalModel
from transferiq.models.filters import ALL_MDCS, Scope


def clinical_outcomes(model: AnalyticalModel, scope: Scope = ALL_MDCS) -> DataFrame:
    """Keep published measures by MDC, adding volume only when demand is available."""
    rows = scope.select(model, model.outcome_summary)
    if model.demand is not None:
        keys = ["release_id", "mdc_description"]
        rows = rows.merge(
            model.demand[[*keys, "transfer_count"]],
            on=keys,
            validate="one_to_one",
            how="left",
        )
    return rows.sort_values("mdc_description", ignore_index=True)
