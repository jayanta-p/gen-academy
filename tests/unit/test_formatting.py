"""Separate clinical value status from presentation rounding."""

import pandas as pd
import pytest

from transferiq.visualization.formatting import (
    days,
    number,
    percentage_points,
    short_name,
)

pytestmark = pytest.mark.unit


@pytest.mark.parametrize(
    ("value", "display"),
    [
        (None, "N/A"),
        (pd.NA, "N/A"),
        (0, "0.00%"),
        (0.02935, "2.94%"),
        (0.0293499, "2.93%"),
    ],
)
def test_rates(value, display):
    assert number(value, 2, percent=True) == display
    if display == "N/A":
        assert percentage_points(value) is None
    else:
        assert percentage_points(value) == float(display[:-1])


def test_counts_days_and_labels():
    assert number(37439) == "37,439"
    assert days(5.5) == "5.5 days"
    assert days(29) == "29 days"
    assert days(None) == "N/A"
    assert short_name("Burns") == "Burns"
    assert short_name("A" * 70).endswith("…")
