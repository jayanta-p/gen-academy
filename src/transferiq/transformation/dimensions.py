"""Build release-specific dimensions using the published labels as keys."""

import pandas as pd  # type: ignore[import-untyped]

from transferiq.models.datasets import DataIntegrityError
from transferiq.validation.schemas import GROUPS, OVERALL


def demographic_dimension() -> pd.DataFrame:
    """Keep identically named subgroups distinct by category."""
    rows = [
        (category, group) for category, groups in GROUPS.items() for group in groups
    ]
    return pd.DataFrame([(OVERALL, None), *rows], columns=["category", "subcategory"])


def facility_dimension(activity: pd.DataFrame) -> pd.DataFrame:
    """Require exactly one published name per receiving identifier."""
    fields = ["release_id", "receiving_facility_id", "receiving_facility_name"]
    result = activity[fields].drop_duplicates()
    if result.receiving_facility_id.duplicated().any():
        raise DataIntegrityError("Multiple names for a receiving facility")
    return result.sort_values("receiving_facility_id", ignore_index=True)


def mdc_dimension(release: str, names: set[str]) -> pd.DataFrame:
    """Keep descriptions intact without inventing official codes."""
    return pd.DataFrame({"release_id": release, "mdc_description": sorted(names)})
