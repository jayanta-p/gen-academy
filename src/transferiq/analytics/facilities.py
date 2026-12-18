"""Published receiving activity and concentration shares (KPI-002, 003, 010, 011)."""

import pandas as pd  # type: ignore[import-untyped]

from transferiq.models.datasets import AnalyticalModel
from transferiq.models.filters import ALL_MDCS, Scope, limit_rows


def rank_facilities(
    model: AnalyticalModel, scope: Scope = ALL_MDCS, *, top_n: int | None = None
) -> pd.DataFrame:
    """Rank reporting IDs by published counts within the selected MDC population."""
    activity = scope.select(model, model.locations)
    rows = activity.groupby(
        ["release_id", "receiving_facility_id", "receiving_facility_name"],
        as_index=False,
    ).agg(
        reported_transfer_count=("reported_transfer_count", "sum"),
        reported_mdc_count=("mdc_description", "nunique"),
    )
    rows = rows.sort_values(
        ["reported_transfer_count", "receiving_facility_id"],
        ascending=[False, True],
        ignore_index=True,
    )
    counts = rows.reported_transfer_count
    rows["facility_rank"] = counts.rank(method="min", ascending=False).astype("Int64")
    rows["share_denominator"] = counts.sum()
    rows["facility_share"] = counts / counts.sum() if len(rows) else pd.NA
    return limit_rows(rows, top_n, "reported_transfer_count")


def facility_profile(
    model: AnalyticalModel, receiving_facility_id: str, scope: Scope = ALL_MDCS
) -> pd.DataFrame:
    """Return published mix within one hospital. Missing combinations stay absent."""
    rows = scope.select(model, model.locations)
    if model.facility_dimension is None or receiving_facility_id not in set(
        model.facility_dimension.receiving_facility_id
    ):
        raise ValueError("Unknown receiving facility")
    profile = rows.loc[rows.receiving_facility_id == receiving_facility_id].copy()
    counts = profile.reported_transfer_count
    profile["mix_denominator"] = counts.sum()
    profile["clinical_mix_share"] = counts / counts.sum() if len(profile) else pd.NA
    return profile.sort_values(
        ["reported_transfer_count", "mdc_description"],
        ascending=[False, True],
        ignore_index=True,
    )
