"""Independently verified 2021 publication expectations."""

import pytest

from transferiq.config.settings import Source
from transferiq.models.validation import Severity

pytestmark = [pytest.mark.regression, pytest.mark.requires_source_data]


def test_release_contract(published):
    assert set(published.frames) == set(Source), published.findings
    assert published.release == "2021"
    assert len(published.fingerprints) == 4
    assert sum(map(len, published.frames.values())) == 962
    assert published.counts == {
        "encounters_rows": 544,
        "locations_rows": 343,
        "outcomes_rows": 75,
        "named_mdcs": 25,
        "location_mdcs": 14,
        "unreported_mdcs": 11,
        "facilities": 112,
        "suppressed": 101,
        "explicit_zeros": 26,
        "structural_blanks": 25,
        "named_transfers": 37439,
        "published_transfers": 22798,
        "Age": 37709,
        "Race": 37709,
        "Language": 37709,
        "Payer": 37709,
        "Sex": 37708,
    }
    assert all(not published.blocked(s) for s in Source)
    assert published.counts["Age"] - published.counts["named_transfers"] == 270
    assert (
        published.counts["named_transfers"] - published.counts["published_transfers"]
        == 14641
    )
    assert (
        sum(
            f.code == "summary_difference" and f.severity == Severity.WARNING
            for f in published.findings
        )
        == 5
    )
    gaps = [f.message for f in published.findings if f.code == "absent_group"]
    assert gaps == ["Unavailable: Age, 65+, Pregnancy, Childbirth & the Puerperium"]


def test_published_observations(published):
    encounters = published.frames[Source.ENCOUNTERS]
    suppressed = encounters[encounters.TransferCount == "Less than 11"]
    assert suppressed.Category.value_counts().to_dict() == {
        "Payer": 30,
        "Race": 36,
        "Language": 18,
        "Age": 17,
    }
    overall = encounters[encounters.Category == "Overall"]
    assert sorted(overall.TransferCount, reverse=True)[:3] == [9468, 6887, 3914]
    assert round(overall.TransferPercent.max() * 100, 2) == 13.35
    assert len(encounters[encounters.MDC_DESC == "Overall"]) == 20
    trauma = encounters[encounters.MDC_DESC == "Multiple Significant Trauma"]
    assert trauma[trauma.Category == "Sex"].TransferCount.sum() == 380
    assert trauma[trauma.Category == "Overall"].TransferCount.item() == 381
    locations = published.frames[Source.LOCATIONS]
    assert locations.Facility_Name.nunique() == 112
    assert (locations.Count.min(), locations.Count.max()) == (25, 1032)
    outcomes = published.frames[Source.OUTCOMES]
    assert (outcomes.Value == 0).sum() == 3
    assert outcomes.groupby("Outcome").Value.max().to_dict() == {
        "Median Length of Stay": 29,
        "Percent of Inpatient Deaths": 19.7,
        "Percent of Leaving Against Medical Advice (AMA)": 11.6,
    }
