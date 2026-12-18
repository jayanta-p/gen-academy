"""Clinical demand, ranks and Pareto contributions (KPI-001, 004–009)."""

import pandas as pd  # type: ignore[import-untyped]

from transferiq.models.datasets import AnalyticalModel
from transferiq.models.filters import ALL_MDCS, Scope, limit_rows


def clinical_demand(
    model: AnalyticalModel, scope: Scope = ALL_MDCS, *, top_n: int | None = None
) -> pd.DataFrame:
    """Rank within scope while retaining the full release as the share denominator."""
    full = Scope().select(model, model.demand)
    denominator = int(full.transfer_count.sum())
    frame = scope.select(model, full).sort_values(
        ["transfer_count", "mdc_description"],
        ascending=[False, True],
        ignore_index=True,
    )
    for metric, rank in (
        ("transfer_count", "transfer_volume_rank"),
        ("transfer_rate", "transfer_rate_rank"),
    ):
        frame[rank] = frame[metric].rank(method="min", ascending=False).astype("Int64")
    frame["share_denominator"] = denominator
    divisor = frame.share_denominator.astype("Int64").where(frame.share_denominator > 0)
    frame["transfer_share"] = frame.transfer_count / divisor
    frame["cumulative_transfer_share"] = frame.transfer_count.cumsum() / divisor
    return limit_rows(frame, top_n, "transfer_count")


def pareto_prefix(
    model: AnalyticalModel, scope: Scope = ALL_MDCS, threshold: float = 0.8
) -> int | None:
    """Return the shortest prefix reaching the statewide target, or None if unreachable."""
    if not 0 < threshold <= 1:
        raise ValueError("Expected a threshold in (0, 1]")
    ranked = clinical_demand(model, scope)
    reached = ranked.cumulative_transfer_share.ge(threshold).fillna(False)
    return int(reached.idxmax()) + 1 if reached.any() else None
