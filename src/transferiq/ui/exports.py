"""Prepare a spreadsheet-safe UTF-8 download without modifying the analytical view."""

from pandas import DataFrame  # type: ignore[import-untyped]


def _safe(value: object) -> object:
    if isinstance(value, str) and value.lstrip().startswith(("=", "+", "-", "@")):
        return "'" + value
    return value


def export_csv(rows: DataFrame, *, population: str) -> bytes:
    """Preserve full precision, labels, disclosure fields and scope at export."""
    table = rows.copy()
    table["selection"] = population
    table["rate_and_share_unit"] = "proportion"
    for column in table.select_dtypes(include=["object", "string"]).columns:
        table[column] = table[column].map(_safe)
    return str(table.to_csv(index=False, na_rep="N/A")).encode("utf-8-sig")
