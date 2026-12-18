"""Check numeric domains and published category membership."""

import pandas as pd
import pytest

from transferiq.config.settings import Source
from transferiq.models.validation import Report
from transferiq.validation.rules import validate
from transferiq.validation.schemas import LOS, SCHEMAS

pytestmark = pytest.mark.validation
DEATH = "Percent of Inpatient Deaths"


@pytest.mark.parametrize(
    ("source", "row", "code"),
    [
        (Source.ENCOUNTERS, ("Overall", None, None, 0, 0), "mdc"),
        (Source.ENCOUNTERS, ("Overall", "Other", "A", 0, 0), "overall_scope"),
        (Source.ENCOUNTERS, ("Age", "bad", "A", 0, 0), "demographic_group"),
        (Source.ENCOUNTERS, ("Other", "Female", "A", 0, 0), "demographic_group"),
        (Source.ENCOUNTERS, ("Sex", "Male", "A", 1, 0), None),
        (Source.LOCATIONS, (12345678, "Name", "A", 25), "facility_id"),
        (Source.LOCATIONS, (123456789, None, "A", 25), "facility_name"),
        (Source.LOCATIONS, (123456789, "Name", "A", 24), "published_count"),
        (Source.LOCATIONS, (123456789, "Name", "A", 25.5), "published_count"),
        (Source.LOCATIONS, (123456789, "Name", "Overall", 25), "mdc"),
        (Source.OUTCOMES, ("A", "unknown", 1), "outcome_measure"),
        (Source.OUTCOMES, ("A", LOS, -1), "outcome_value"),
        (Source.OUTCOMES, ("A", LOS, 150.5), None),
        (Source.OUTCOMES, ("A", DEATH, 100), None),
        (Source.OUTCOMES, ("A", DEATH, 101), "outcome_value"),
        (Source.OUTCOMES, ("A", DEATH, None), "outcome_value"),
    ],
)
def test_domain(source, row, code):
    report = Report()
    validate(
        source,
        pd.DataFrame([row], columns=SCHEMAS[source].columns, dtype=object),
        report,
    )
    assert [f.code for f in report.findings] == ([code] if code else [])


@pytest.mark.parametrize(
    "rate", [-1, 1.01, None, "0.25", True, float("nan"), float("inf")]
)
def test_invalid_proportion(rate):
    report = Report()
    validate(
        Source.ENCOUNTERS,
        pd.DataFrame(
            [["Overall", None, "A", rate, 1]],
            columns=SCHEMAS[Source.ENCOUNTERS].columns,
            dtype=object,
        ),
        report,
    )
    assert report.findings[0].code == "transfer_rate"


def test_inconsistent_facility():
    report = Report()
    rows = [[123456789, "Name", "A", 25], ["123456789", "Other", "B", 25]]
    validate(
        Source.LOCATIONS,
        pd.DataFrame(rows, columns=SCHEMAS[Source.LOCATIONS].columns),
        report,
    )
    assert report.findings[0].code == "facility_mapping"
