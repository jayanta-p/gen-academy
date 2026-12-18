"""Locations and publication rules for the supplied HCAI release."""

from enum import StrEnum
from pathlib import Path


class Source(StrEnum):
    """Workbook names also used as stable report keys."""

    ENCOUNTERS = "encounters"
    LOCATIONS = "locations"
    OUTCOMES = "outcomes"

    @property
    def filename(self) -> str:
        """Return the publisher's original workbook name."""
        return f"hospital-transfers-by-major-diagnostic-category-mdc-{self.value}.xlsx"


DATA_DIR = Path(__file__).resolve().parents[3] / "data"
RELEASE = "2021"
SHEET = "Sheet1"
SUPPRESSION = "Less than 11"
FACILITY_THRESHOLD = 25
