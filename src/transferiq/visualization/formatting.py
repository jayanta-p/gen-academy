"""Display numbers only after analytical operations are complete."""

from decimal import ROUND_HALF_UP, Decimal

import pandas as pd  # type: ignore[import-untyped]


def number(value: object, places: int = 0, *, percent: bool = False) -> str:
    """Use decimal half-up rounding and preserve the difference between zero and missing."""
    if pd.isna(value):
        return "N/A"
    amount = Decimal(str(value)) * (100 if percent else 1)
    rounded = amount.quantize(Decimal(1).scaleb(-places), rounding=ROUND_HALF_UP)
    return f"{rounded:,.{places}f}" + ("%" if percent else "")


def percentage_points(value: object) -> float | None:
    """Keep displayed table values numeric so sorting follows the measure."""
    if pd.isna(value):
        return None
    return float(
        (Decimal(str(value)) * 100).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    )


def days(value: object) -> str:
    """Show at most one fractional day."""
    if pd.isna(value):
        return "N/A"
    return number(value, 1).removesuffix(".0") + " days"


def short_name(name: str) -> str:
    """Shorten long axes only. Tooltips and tables retain the complete label."""
    label = name.removeprefix("Diseases & Disorders of the ").removesuffix(" System")
    return label if len(label) <= 29 else label[:27].rstrip() + "…"
