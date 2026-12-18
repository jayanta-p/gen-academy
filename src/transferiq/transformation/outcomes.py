"""Normalize published outcome units before pivoting unique observations."""

import pandas as pd  # type: ignore[import-untyped]

from transferiq.models.datasets import DataIntegrityError
from transferiq.validation.schemas import LOS

FIELDS = {
    LOS: "median_length_of_stay",
    "Percent of Inpatient Deaths": "inpatient_mortality_rate",
    "Percent of Leaving Against Medical Advice (AMA)": "ama_rate",
}


def transform_outcomes(
    raw: pd.DataFrame, release: str
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Return long and wide outcomes. Rates are proportions and LOS is in days."""
    frame = raw.rename(
        columns={
            "MDC_DESC": "mdc_description",
            "Outcome": "outcome_measure",
            "Value": "outcome_value_raw",
        }
    ).copy()
    frame["release_id"] = release
    days = frame.outcome_measure == LOS
    frame["outcome_unit"] = days.map({True: "days", False: "proportion"})
    values = frame.outcome_value_raw.astype("Float64")
    frame["outcome_value"] = values.where(days, values / 100)
    keys = ["release_id", "mdc_description"]
    if (
        frame.duplicated([*keys, "outcome_measure"]).any()
        or not frame.outcome_measure.isin(FIELDS).all()
    ):
        raise DataIntegrityError("Duplicate or unknown outcome measure")
    wide = frame.pivot(
        index=keys, columns="outcome_measure", values="outcome_value"
    ).reindex(columns=list(FIELDS))
    if wide.isna().any().any():
        raise DataIntegrityError("Incomplete outcome set")
    return frame, wide.rename(columns=FIELDS).rename_axis(columns=None).reset_index()
