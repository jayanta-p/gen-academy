"""Exercise temporary workbooks, metadata and fault isolation."""

from hashlib import sha256

import pytest
from openpyxl import Workbook

from transferiq.config.settings import Source
from transferiq.ingestion.sources import load_sources
from transferiq.models.validation import Severity

pytestmark = pytest.mark.integration


@pytest.mark.parametrize("content", [None, b"broken", b'{"temporal_coverage":"2020"}'])
def test_unverified_release(tmp_path, content):
    if content is not None:
        (tmp_path / "datapackage.json").write_bytes(content)
    report = load_sources(tmp_path)
    assert not report.frames
    assert all(report.blocked(s) for s in Source)


@pytest.mark.parametrize(
    "failure", ["missing", "corrupt", "wrong_sheet", "empty", "bad_schema"]
)
def test_bad_workbook_isolated(package, failure):
    source = Source.LOCATIONS
    path = package / source.filename
    before = load_sources(package)
    assert before.fingerprints[path.name] == sha256(path.read_bytes()).hexdigest()
    if failure == "missing":
        path.unlink()
    elif failure == "corrupt":
        path.write_bytes(b"Invalid content")
    else:
        book = Workbook()
        if failure != "wrong_sheet":
            book.active.title = "Sheet1"
        if failure == "bad_schema":
            book.active.append(["Unknown"])
            book.active.append([1])
        book.save(path)
    after = load_sources(package)
    assert after.fingerprints != before.fingerprints
    assert set(after.frames) == {Source.ENCOUNTERS, Source.OUTCOMES}
    assert after.blocked(source)
    assert any(
        f.severity in (Severity.ERROR, Severity.CRITICAL) for f in after.findings
    )


def test_no_encounter_reference(package):
    (package / Source.ENCOUNTERS.filename).unlink()
    report = load_sources(package)
    assert set(report.frames) == {Source.OUTCOMES, Source.LOCATIONS}
    assert "unreported_mdcs" not in report.counts
