"""Reconcile independent aggregate populations without joining raw tables."""

from pandas import DataFrame  # type: ignore[import-untyped]

from transferiq.config.settings import SUPPRESSION, Source
from transferiq.models.validation import Report, Severity
from transferiq.validation.schemas import GROUPS, MEASURES, OVERALL

ENC = Source.ENCOUNTERS
LOC = Source.LOCATIONS
OUT = Source.OUTCOMES


def _encounters(frame: DataFrame, report: Report) -> set[str]:
    overall = frame[frame.Category == OVERALL]
    names = set(overall.MDC_DESC)
    report.counts.update(
        named_mdcs=len(names),
        structural_blanks=len(overall),
        suppressed=int((frame.TransferCount == SUPPRESSION).sum()),
        explicit_zeros=int((frame.TransferCount == 0).sum()),
    )
    report.add(
        ENC,
        Severity.INFO,
        "structural_blanks",
        "Overall subcategories are blank by design",
    )
    if not names or set(frame.MDC_DESC) - names - {OVERALL}:
        report.add(
            ENC, Severity.ERROR, "mdc_reference", "Missing or unmatched named MDC"
        )
        return names
    if SUPPRESSION in overall.TransferCount.values:
        report.add(
            ENC,
            Severity.ERROR,
            "suppressed_total",
            "Cannot report complete named MDC total",
        )
        return names
    total = int(overall.TransferCount.sum())
    report.counts["named_transfers"] = total
    for category, groups in GROUPS.items():
        rows = frame[frame.Category == category]
        summary = rows[rows.MDC_DESC == OVERALL]
        if (
            set(summary.Subcategory) != set(groups)
            or SUPPRESSION in summary.TransferCount.values
        ):
            report.add(
                ENC,
                Severity.WARNING,
                "incomplete_summary",
                f"{category} summary unavailable",
            )
        else:
            subtotal = int(summary.TransferCount.sum())
            report.counts[category] = subtotal
            if subtotal != total:
                report.add(
                    ENC,
                    Severity.WARNING,
                    "summary_difference",
                    f"{category} summary minus named MDC total: {subtotal - total:+d}",
                )
        observed = set(zip(rows.Subcategory, rows.MDC_DESC, strict=True))
        for group in groups:
            for mdc in sorted(names):
                if (group, mdc) not in observed:
                    report.add(
                        ENC,
                        Severity.WARNING,
                        "absent_group",
                        f"Unavailable: {category}, {group}, {mdc}",
                    )
    return names


def reconcile(report: Report) -> None:
    """Check eligible frames and withhold incompatible sources without imputing gaps."""
    names = _encounters(report.frames[ENC], report) if ENC in report.frames else None
    if report.blocked(ENC):
        # An invalid reference cannot disqualify independent observations.
        names = None
    if OUT in report.frames:
        outcomes = report.frames[OUT]
        by_mdc = outcomes.groupby("MDC_DESC")["Outcome"]
        if any(set(series) != MEASURES for _, series in by_mdc):
            report.add(
                OUT,
                Severity.ERROR,
                "incomplete_outcomes",
                "Expected three distinct measures per MDC",
            )
        if names and set(outcomes.MDC_DESC) != names:
            report.add(
                OUT,
                Severity.ERROR,
                "outcome_mdcs",
                "Outcome and encounter MDC sets differ",
            )
    if LOC in report.frames:
        locations = report.frames[LOC]
        published = set(locations.MDC_DESC)
        if names and not published <= names:
            report.add(
                LOC, Severity.ERROR, "location_mdcs", "Unrecognized receiving MDC"
            )
        else:
            if names:
                report.counts["unreported_mdcs"] = len(names - published)
            report.counts.update(
                location_mdcs=len(published),
                facilities=len({str(int(v)) for v in locations.Oshpd_Id9}),
                published_transfers=int(locations.Count.sum()),
            )
            report.add(
                LOC,
                Severity.INFO,
                "published_only",
                "Only published facility-MDC counts are available",
            )
    for source in list(report.frames):
        if report.blocked(source):
            del report.frames[source]
