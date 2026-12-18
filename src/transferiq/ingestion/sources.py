"""Read the supplied release and return evidence for each independent workbook."""

import json
import logging
from hashlib import sha256
from pathlib import Path

from transferiq.config.settings import DATA_DIR, RELEASE, Source
from transferiq.ingestion.excel import WorkbookError, read_excel
from transferiq.models.validation import Report, Severity
from transferiq.validation.reconciliation import reconcile
from transferiq.validation.rules import validate

LOGGER = logging.getLogger(__name__)


def _read(directory: Path, name: str, report: Report) -> bytes:
    path = (directory / name).resolve()
    if path.parent != directory.resolve():
        raise OSError("Unexpected source location")
    content = path.read_bytes()
    report.fingerprints[name] = sha256(content).hexdigest()
    return content


def load_sources(directory: Path = DATA_DIR) -> Report:
    """Validate the 2021 package. Inspect findings before using eligible frames."""
    report = Report()
    try:
        metadata = json.loads(_read(directory, "datapackage.json", report))
        period = f"January {RELEASE} - December {RELEASE}"
        if (
            not isinstance(metadata, dict)
            or str(metadata.get("temporal_coverage")).split(",")[0] != period
        ):
            raise ValueError("Unexpected reporting period")
    except (ValueError, OSError):
        for source in Source:
            report.add(
                source, Severity.CRITICAL, "metadata", "Cannot verify release metadata"
            )
        LOGGER.error("Release metadata missing, invalid or incompatible")
        return report

    for source in Source:
        try:
            frame = read_excel(_read(directory, source.filename, report))
        except (WorkbookError, OSError) as exc:
            report.add(
                source,
                Severity.CRITICAL,
                "workbook",
                str(exc)
                if isinstance(exc, WorkbookError)
                else "Cannot read source file",
            )
            LOGGER.error("Cannot ingest %s", source)
            continue
        validate(source, frame, report)
        if not report.blocked(source):
            report.frames[source] = frame
            LOGGER.info("Loaded %s rows for %s", len(frame), source)
    reconcile(report)
    return report
