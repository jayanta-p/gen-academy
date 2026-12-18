"""Construct independent analytical tables and a grain-safe clinical summary."""

import pandas as pd  # type: ignore[import-untyped]

from transferiq.config.settings import Source
from transferiq.models.datasets import AnalyticalModel, DataIntegrityError
from transferiq.models.validation import Report
from transferiq.transformation.dimensions import (
    demographic_dimension,
    facility_dimension,
    mdc_dimension,
)
from transferiq.transformation.encounters import transform_encounters
from transferiq.transformation.locations import transform_locations
from transferiq.transformation.outcomes import transform_outcomes
from transferiq.validation.schemas import OVERALL, SCHEMAS

KEYS = ["release_id", "mdc_description"]


def _align(
    demand: pd.DataFrame, wide: pd.DataFrame | None, activity: pd.DataFrame | None
) -> pd.DataFrame:
    result = demand.copy()
    names = set(demand.mdc_description)
    if wide is not None:
        if set(wide.mdc_description) != names:
            raise DataIntegrityError("Outcomes and demand require identical MDCs")
        result = result.merge(wide, on=KEYS, how="left", validate="one_to_one")
    if activity is not None:
        if not set(activity.mdc_description) <= names:
            raise DataIntegrityError("Unknown facility MDC")
        totals = activity.groupby(KEYS, as_index=False).agg(
            reported_transfer_count=("reported_transfer_count", "sum"),
            reported_facility_count=("receiving_facility_id", "nunique"),
        )
        totals["reported_facility_count"] = totals.reported_facility_count.astype(
            "Int64"
        )
        result = result.merge(totals, on=KEYS, how="left", validate="one_to_one")
        if (
            result.reported_transfer_count.sum()
            != activity.reported_transfer_count.sum()
        ):
            raise DataIntegrityError("Facility reconciliation failed")
        denominator = result.transfer_count.where(result.transfer_count > 0)
        result["facility_publication_ratio"] = (
            result.reported_transfer_count / denominator
        )
    if (
        len(result) != len(demand)
        or result.transfer_count.sum() != demand.transfer_count.sum()
    ):
        raise DataIntegrityError("Clinical aggregation changed transfer counts")
    return result


def build_model(report: Report) -> AnalyticalModel:
    """Build independent views only from eligible Phase 2 frames for one release."""
    release = report.release
    frames = {s: f for s, f in report.frames.items() if not report.blocked(s)}
    for source, frame in frames.items():
        if frame.empty or frame.duplicated(list(SCHEMAS[source].key)).any():
            raise DataIntegrityError(f"Empty or duplicate observations in {source}")
    demand = demographics = activity = facilities = outcomes = wide = summary = None
    names: set[str] = set()
    if Source.LOCATIONS in frames:
        activity = transform_locations(frames[Source.LOCATIONS], release)
        if activity.duplicated([*KEYS, "receiving_facility_id"]).any():
            raise DataIntegrityError("Duplicate canonical facility key")
        facilities = facility_dimension(activity)
        names.update(activity.mdc_description)
    if Source.OUTCOMES in frames:
        outcomes, wide = transform_outcomes(frames[Source.OUTCOMES], release)
        names.update(wide.mdc_description)
    if Source.ENCOUNTERS in frames:
        demand, demographics = transform_encounters(frames[Source.ENCOUNTERS], release)
        names = set(demand.mdc_description)
        if not names or OVERALL in names or demand.transfer_count.isna().any():
            raise DataIntegrityError("Named demand requires complete overall counts")
        summary = _align(demand, wide, activity)
    return AnalyticalModel(
        release=release,
        fingerprints=report.fingerprints.copy(),
        findings=tuple(report.findings),
        counts=report.counts.copy(),
        demand=demand,
        demographics=demographics,
        locations=activity,
        outcomes=outcomes,
        clinical_summary=summary,
        mdc_dimension=mdc_dimension(release, names),
        facility_dimension=facilities,
        demographic_dimension=demographic_dimension(),
        outcome_summary=wide,
    )
