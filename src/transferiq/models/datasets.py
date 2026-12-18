"""In-memory views for a single validated release."""

from dataclasses import dataclass

from pandas import DataFrame  # type: ignore[import-untyped]

from transferiq.models.validation import Finding


class DataIntegrityError(ValueError):
    """A key or population no longer matches its validated source."""


class UnavailableError(ValueError):
    """A requested view lacks an eligible source."""


@dataclass(frozen=True)
class AnalyticalModel:
    """Treat the contained DataFrames as read-only. None denotes a blocked source."""

    release: str
    fingerprints: dict[str, str]
    findings: tuple[Finding, ...]
    counts: dict[str, int]
    demand: DataFrame | None
    demographics: DataFrame | None
    locations: DataFrame | None
    outcomes: DataFrame | None
    clinical_summary: DataFrame | None
    mdc_dimension: DataFrame
    facility_dimension: DataFrame | None
    demographic_dimension: DataFrame
    outcome_summary: DataFrame | None
