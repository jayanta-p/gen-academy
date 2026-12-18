"""Structured results for callers independent of Streamlit."""

from dataclasses import dataclass, field
from enum import StrEnum

from pandas import DataFrame  # type: ignore[import-untyped]

from transferiq.config.settings import RELEASE, Source


class Severity(StrEnum):
    """Only errors and critical failures prevent use of a source."""

    INFO = "info"
    WARNING = "warning"
    ERROR = "error"
    CRITICAL = "critical"


@dataclass(frozen=True)
class Finding:
    """Identify a rule, affected dataset and optional one-based Excel row."""

    source: Source
    severity: Severity
    code: str
    message: str
    row: int | None = None


@dataclass
class Report:
    """Retain source evidence separately from eligible raw observations."""

    release: str = RELEASE
    fingerprints: dict[str, str] = field(default_factory=dict)
    findings: list[Finding] = field(default_factory=list)
    frames: dict[Source, DataFrame] = field(default_factory=dict)
    counts: dict[str, int] = field(default_factory=dict)

    def blocked(self, source: Source) -> bool:
        """Return whether any finding prevents using this workbook."""
        return any(
            finding.source == source
            and finding.severity in (Severity.ERROR, Severity.CRITICAL)
            for finding in self.findings
        )

    def add(
        self,
        source: Source,
        severity: Severity,
        code: str,
        message: str,
        row: int | None = None,
    ) -> None:
        """Keep findings even when the corresponding frame is withheld."""
        self.findings.append(Finding(source, severity, code, message, row))
