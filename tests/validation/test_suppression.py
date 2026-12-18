"""Prevent disclosure states from becoming fabricated counts."""

import pandas as pd
import pytest

from transferiq.config.settings import Source
from transferiq.models.validation import Report
from transferiq.validation.rules import validate
from transferiq.validation.schemas import SCHEMAS

pytestmark = pytest.mark.validation


@pytest.mark.parametrize(
    "count", [-1, 2.5, "<11", "11", None, pd.NA, False, float("inf")]
)
def test_reject_invalid_counts(count):
    source = Source.ENCOUNTERS
    report = Report()
    frame = pd.DataFrame(
        [["Age", "65+", "A", 0.1, count]], columns=SCHEMAS[source].columns, dtype=object
    )
    validate(source, frame, report)
    assert report.findings[0].code == "transfer_count"


def test_preserve_raw_cells(package):
    from transferiq.ingestion.sources import load_sources

    report = load_sources(package)
    frame = report.frames[Source.ENCOUNTERS]
    assert frame.TransferCount.tolist() == [40, "Less than 11", 0]
    assert frame.TransferPercent.tolist() == [0.02, 0.05, 0]
    assert frame.Subcategory.iloc[0] is None
    assert report.counts["suppressed"] == report.counts["explicit_zeros"] == 1
    assert "Age" not in report.counts
