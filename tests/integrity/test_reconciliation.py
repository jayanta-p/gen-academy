"""Prevent invalid comparisons across independent workbooks."""

import pytest

from transferiq.config.settings import Source
from transferiq.ingestion.sources import load_sources
from transferiq.validation.reconciliation import reconcile

pytestmark = pytest.mark.integrity


@pytest.mark.parametrize(
    ("source", "field", "replacement", "code"),
    [
        (Source.LOCATIONS, "MDC_DESC", "B", "location_mdcs"),
        (Source.OUTCOMES, "MDC_DESC", "B", "outcome_mdcs"),
        (Source.ENCOUNTERS, "TransferCount", "Less than 11", "suppressed_total"),
    ],
)
def test_incompatible_source(package, source, field, replacement, code):
    report = load_sources(package)
    report.frames[source][field] = replacement
    report.counts.clear()
    reconcile(report)
    assert source not in report.frames
    assert any(f.code == code for f in report.findings)


def test_missing_measure(package):
    report = load_sources(package)
    report.frames[Source.OUTCOMES] = report.frames[Source.OUTCOMES].iloc[:-1]
    reconcile(report)
    assert report.blocked(Source.OUTCOMES)


def test_invalid_reference_preserves_independent_sources(package):
    report = load_sources(package)
    frame = report.frames[Source.ENCOUNTERS]
    frame.loc[frame.Category == "Overall", "MDC_DESC"] = "unmatched"
    report.counts.clear()
    reconcile(report)
    assert report.blocked(Source.ENCOUNTERS)
    assert set(report.frames) == {Source.OUTCOMES, Source.LOCATIONS}
    assert "unreported_mdcs" not in report.counts


def test_independent_totals(package):
    report = load_sources(package)
    assert report.counts["named_transfers"] == 40
    assert report.counts["published_transfers"] == 25
    assert report.counts["facilities"] == 1
    assert report.counts["unreported_mdcs"] == 0
    assert any(f.code == "absent_group" for f in report.findings)
