"""Separate named clinical totals from overlapping demographic summaries."""

import pandas as pd  # type: ignore[import-untyped]

from transferiq.config.settings import SUPPRESSION
from transferiq.validation.schemas import OVERALL


def transform_encounters(
    raw: pd.DataFrame, release: str
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Keep raw counts and distinguish suppressed, missing and reported zero."""
    frame = raw.rename(
        columns={
            "Category": "category",
            "Subcategory": "subcategory",
            "MDC_DESC": "mdc_description",
            "TransferPercent": "transfer_rate",
            "TransferCount": "transfer_count_raw",
        }
    ).copy()
    frame["release_id"] = release
    raw_counts = frame.transfer_count_raw
    frame["is_suppressed"] = raw_counts.eq(SUPPRESSION).fillna(False)
    frame["transfer_count"] = raw_counts.mask(frame.is_suppressed).astype("Int64")
    frame["count_status"] = "reported"
    frame.loc[frame.transfer_count.eq(0), "count_status"] = "reported_zero"
    frame.loc[raw_counts.isna(), "count_status"] = "missing"
    frame.loc[frame.is_suppressed, "count_status"] = "suppressed"
    frame["transfer_rate"] = frame.transfer_rate.astype("Float64")
    frame["mdc_scope"] = "named"
    frame.loc[frame.mdc_description == OVERALL, "mdc_scope"] = "all"
    overall = frame.category == OVERALL
    return frame.loc[overall].copy(), frame.loc[~overall].copy()
