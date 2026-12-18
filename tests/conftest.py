"""Small synthetic snapshots and the independent published release."""

from pathlib import Path

import pytest
from openpyxl import Workbook

from transferiq.config.settings import Source
from transferiq.ingestion.sources import load_sources
from transferiq.models.datasets import AnalyticalModel
from transferiq.models.validation import Report
from transferiq.transformation.analytical_model import build_model
from transferiq.validation.schemas import MEASURES, SCHEMAS


@pytest.fixture(scope="session")
def published() -> Report:
    return load_sources()


@pytest.fixture
def model(package: Path) -> AnalyticalModel:
    """Independent synthetic model for each test."""
    return build_model(load_sources(package))


@pytest.fixture
def release_model(published: Report) -> AnalyticalModel:
    """Fresh views of the unmodified published release."""
    return build_model(published)


@pytest.fixture
def ranked_model(package: Path) -> AnalyticalModel:
    """Known ties, two reporting facilities and a clinical category without activity."""
    report = load_sources(package)
    del report.frames[Source.OUTCOMES]
    demand = report.frames[Source.ENCOUNTERS]
    for name, count, rate in [("B", 40, 0.04), ("C", 20, 0.01)]:
        demand.loc[len(demand)] = ["Overall", None, name, rate, count]
    locations = report.frames[Source.LOCATIONS]
    locations.loc[1] = [123456789, "Facility", "B", 25]
    locations.loc[2] = [123456780, "Hospital", "B", 50]
    report.counts.clear()
    return build_model(report)


@pytest.fixture
def package(tmp_path: Path) -> Path:
    """Create a single-MDC test release without touching the published files."""
    (tmp_path / "datapackage.json").write_text(
        '{"temporal_coverage":"January 2021 - December 2021"}', encoding="utf-8"
    )
    rows = {
        Source.ENCOUNTERS: [
            ("Overall", None, "A", 0.02, 40),
            ("Sex", "Female", "A", 0.05, "Less than 11"),
            ("Age", "65+", "A", 0, 0),
        ],
        Source.LOCATIONS: [(123456789, "Facility", "A", 25)],
        Source.OUTCOMES: [("A", name, 5.5) for name in sorted(MEASURES)],
    }
    for source, values in rows.items():
        book = Workbook()
        sheet = book.active
        sheet.title = "Sheet1"
        sheet.append(SCHEMAS[source].columns)
        for row in values:
            sheet.append(row)
        book.save(tmp_path / source.filename)
    return tmp_path
