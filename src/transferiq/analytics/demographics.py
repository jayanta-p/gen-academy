"""Single-dimension comparisons of published subgroup rates (KPI-016 and 017)."""

import pandas as pd  # type: ignore[import-untyped]

from transferiq.models.datasets import AnalyticalModel
from transferiq.models.filters import Scope
from transferiq.validation.schemas import GROUPS, OVERALL


def compare_groups(
    model: AnalyticalModel,
    category: str,
    *,
    mdc: str = OVERALL,
    reference: str | None = None,
) -> pd.DataFrame:
    """Return one grouping and population, with optional comparison minus reference in points."""
    if category not in GROUPS:
        raise ValueError("Select one demographic category")
    groups = GROUPS[category]
    if reference is not None and reference not in groups:
        raise ValueError("Reference must belong to the selected category")
    scope = Scope() if mdc == OVERALL else Scope((mdc,))
    frame = scope.select(model, model.demographics)
    rows = (
        frame.loc[(frame.category == category) & (frame.mdc_description == mdc)]
        .set_index("subcategory")
        .reindex(groups)
    )
    rows.index.name = "subcategory"
    rows["release_id"] = model.release
    rows["category"] = category
    rows["mdc_description"] = mdc
    rows["mdc_scope"] = "all" if mdc == OVERALL else "named"
    rows["count_status"] = rows.count_status.fillna("unavailable")
    rows["is_suppressed"] = rows.count_status.eq("suppressed")
    if reference is not None:
        rows["reference_group"] = reference
        baseline = rows.at[reference, "transfer_rate"]
        rows["gap_percentage_points"] = (rows.transfer_rate - baseline) * 100
    return rows.reset_index()
