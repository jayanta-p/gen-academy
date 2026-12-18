"""Verify header handling and analytical key enforcement."""

import pandas as pd
import pytest

from transferiq.config.settings import Source
from transferiq.models.validation import Report
from transferiq.validation.rules import validate
from transferiq.validation.schemas import SCHEMAS

pytestmark = pytest.mark.validation
SOURCE = Source.LOCATIONS


@pytest.mark.parametrize(
    ("columns", "code"),
    [
        (["Count"], "missing_columns"),
        (["Count", "Count"], "headers"),
        ([None], "headers"),
    ],
)
def test_bad_headers(columns, code):
    report = Report()
    validate(SOURCE, pd.DataFrame([[1] * len(columns)], columns=columns), report)
    assert report.findings[0].code == code
    assert report.blocked(SOURCE)


def test_empty():
    report = Report()
    validate(SOURCE, pd.DataFrame(columns=SCHEMAS[SOURCE].columns), report)
    assert report.findings[0].code == "empty"


def test_reordered_and_extra_fields():
    report = Report()
    frame = pd.DataFrame(
        [
            {
                "Count": 25,
                "extra": "NA",
                "MDC_DESC": "A",
                "Facility_Name": "Clinic",
                "Oshpd_Id9": "012345678",
            }
        ]
    )
    validate(SOURCE, frame, report)
    assert report.findings[0].code == "extra_columns"
    assert not report.blocked(SOURCE)


@pytest.mark.parametrize("source", list(Source))
def test_duplicate_keys(source, package):
    from transferiq.ingestion.sources import load_sources

    frame = load_sources(package).frames[source]
    report = Report()
    validate(source, pd.concat([frame, frame.iloc[:1]]), report)
    assert report.findings[0].code == "duplicate_key"
    assert report.findings[0].row == len(frame) + 2
