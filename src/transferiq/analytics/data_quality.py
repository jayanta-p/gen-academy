"""Disclosure counts and reconciliation evidence (KPI-018 and 019)."""

from dataclasses import dataclass

from transferiq.models.datasets import AnalyticalModel
from transferiq.models.validation import Finding
from transferiq.validation.schemas import GROUPS


@dataclass(frozen=True)
class QualitySummary:
    """Release-level counts, not patient-level estimates."""

    release: str
    suppressed_cells: int | None
    unreported_mdcs: int | None
    differences: dict[str, int | None]
    findings: tuple[Finding, ...]


def data_quality(model: AnalyticalModel) -> QualitySummary:
    """Report summary minus named demand only for complete source populations."""
    total = model.counts.get("named_transfers")
    gaps = {}
    for category in GROUPS:
        subtotal = model.counts.get(category)
        gaps[category] = None if subtotal is None or total is None else subtotal - total
    return QualitySummary(
        model.release,
        model.counts.get("suppressed"),
        model.counts.get("unreported_mdcs"),
        gaps,
        model.findings,
    )
