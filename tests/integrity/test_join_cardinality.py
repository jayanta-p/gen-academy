"""Reject invalid joins even if a caller changes a validated frame."""

import pandas as pd
import pytest

from transferiq.config.settings import Source
from transferiq.ingestion.sources import load_sources
from transferiq.models.datasets import DataIntegrityError
from transferiq.transformation.analytical_model import build_model

pytestmark = pytest.mark.integrity


@pytest.mark.parametrize("source", list(Source))
def test_duplicate_key(package, source):
    report = load_sources(package)
    rows = report.frames[source]
    report.frames[source] = pd.concat([rows, rows.iloc[:1]])
    with pytest.raises(DataIntegrityError, match="duplicate"):
        build_model(report)


@pytest.mark.parametrize("source", [Source.OUTCOMES, Source.LOCATIONS])
def test_unknown_category(package, source):
    report = load_sources(package)
    report.frames[source]["MDC_DESC"] = "Other"
    with pytest.raises(DataIntegrityError):
        build_model(report)


def test_incomplete_pivot(package):
    report = load_sources(package)
    report.frames[Source.OUTCOMES] = report.frames[Source.OUTCOMES].iloc[:-1]
    with pytest.raises(DataIntegrityError, match="Incomplete"):
        build_model(report)


@pytest.mark.parametrize(
    ("source", "column", "value", "message"),
    [
        (Source.ENCOUNTERS, "TransferCount", "Less than 11", "complete overall"),
        (Source.OUTCOMES, "Outcome", "Unrecognized", "unknown outcome"),
    ],
)
def test_unusable_clinical_inputs(package, source, column, value, message):
    report = load_sources(package)
    report.frames[source].loc[0, column] = value
    with pytest.raises(DataIntegrityError, match=message):
        build_model(report)


def test_canonical_id_collisions(package):
    report = load_sources(package)
    activity = report.frames[Source.LOCATIONS]
    activity.loc[1] = ["123456789", "Facility", "A", 26]
    with pytest.raises(DataIntegrityError, match="canonical facility"):
        build_model(report)
    activity.loc[1] = ["123456789", "Different name", "B", 26]
    with pytest.raises(DataIntegrityError, match="Multiple names"):
        build_model(report)


def test_missing_facility_rows(ranked_model):
    view = ranked_model.clinical_summary
    assert len(view) == 3
    assert view.transfer_count.sum() == 100
    assert view.reported_transfer_count.sum() == 100
    assert view[view.mdc_description == "C"].reported_transfer_count.isna().all()
