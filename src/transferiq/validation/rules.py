"""Validate source domains and keys without changing the original cells."""

import math

from pandas import DataFrame, isna  # type: ignore[import-untyped]

from transferiq.config.settings import FACILITY_THRESHOLD, SUPPRESSION, Source
from transferiq.models.validation import Report, Severity
from transferiq.validation.schemas import GROUPS, LOS, MEASURES, OVERALL, SCHEMAS


def _number(value: object, maximum: float = math.inf, *, whole: bool = False) -> bool:
    if isinstance(value, bool) or not isinstance(value, (float, int)):
        return False
    return (
        math.isfinite(value) and 0 <= value <= maximum and (not whole or value % 1 == 0)
    )


def _text(value: object) -> bool:
    return isinstance(value, str) and bool(value.strip()) and not value.startswith("=")


def _encounter(row: dict[str, object]) -> str | None:
    category, subgroup = row["Category"], row["Subcategory"]
    if category == OVERALL:
        if subgroup is not None or row["MDC_DESC"] == OVERALL:
            return "overall_scope"
    elif not isinstance(category, str) or subgroup not in GROUPS.get(category, ()):
        return "demographic_group"
    if not _number(row["TransferPercent"], 1):
        return "transfer_rate"
    count = row["TransferCount"]
    if count != SUPPRESSION and not _number(count, whole=True):
        return "transfer_count"
    return None


def _location(row: dict[str, object], facilities: dict[str, str]) -> str | None:
    raw, name = row["Oshpd_Id9"], row["Facility_Name"]
    facility = (
        str(int(raw))
        if isinstance(raw, (float, int)) and _number(raw, whole=True)
        else str(raw)
    )
    if len(facility) != 9 or not facility.isascii() or not facility.isdigit():
        return "facility_id"
    if not isinstance(name, str) or not _text(name):
        return "facility_name"
    if facilities.setdefault(facility, name) != name:
        return "facility_mapping"
    count = row["Count"]
    if (
        not isinstance(count, (float, int))
        or not _number(count, whole=True)
        or count < FACILITY_THRESHOLD
    ):
        return "published_count"
    row["Oshpd_Id9"] = facility
    return None


def _outcome(row: dict[str, object]) -> str | None:
    measure = row["Outcome"]
    if measure not in MEASURES:
        return "outcome_measure"
    if not _number(row["Value"], math.inf if measure == LOS else 100):
        return "outcome_value"
    return None


def validate(source: Source, frame: DataFrame, report: Report) -> None:
    """Collect source errors with Excel row numbers, leaving original cells untouched."""
    schema = SCHEMAS[source]
    if frame.empty:
        report.add(source, Severity.ERROR, "empty", "No observations")
        return
    if frame.columns.has_duplicates or not all(_text(c) for c in frame.columns):
        report.add(
            source, Severity.ERROR, "headers", "Duplicate or invalid column names"
        )
        return
    missing = set(schema.columns).difference(frame.columns)
    if missing:
        report.add(
            source, Severity.ERROR, "missing_columns", ", ".join(sorted(missing))
        )
        return
    if len(frame.columns) > len(schema.columns):
        report.add(
            source, Severity.WARNING, "extra_columns", "Review additional fields"
        )

    keys: set[tuple[object, ...]] = set()
    facilities: dict[str, str] = {}
    report.counts[f"{source.value}_rows"] = len(frame)
    for index, values in enumerate(frame.itertuples(index=False, name=None), 2):
        row = {
            k: None if isna(v) else v
            for k, v in zip(frame.columns, values, strict=True)
        }
        mdc = row["MDC_DESC"]
        error: str | None
        if not _text(mdc) or (source != Source.ENCOUNTERS and mdc == OVERALL):
            error = "mdc"
        elif source == Source.ENCOUNTERS:
            error = _encounter(row)
        elif source == Source.LOCATIONS:
            error = _location(row, facilities)
        else:
            error = _outcome(row)
        if error:
            report.add(
                source,
                Severity.ERROR,
                error,
                f"Invalid {error} in {source.value}",
                index,
            )
            continue
        key = tuple(row[c] for c in schema.key)
        if key in keys:
            report.add(
                source,
                Severity.ERROR,
                "duplicate_key",
                "Repeated analytical key",
                index,
            )
        keys.add(key)
