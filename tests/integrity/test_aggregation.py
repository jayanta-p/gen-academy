"""Overlapping demographics never contribute to overall volumes."""

import pandas as pd
import pytest

from transferiq.analytics.demand import clinical_demand
from transferiq.analytics.facilities import rank_facilities
from transferiq.config.settings import Source
from transferiq.ingestion.sources import load_sources
from transferiq.transformation.analytical_model import build_model

pytestmark = pytest.mark.integrity


def test_population_independence(package):
    report = load_sources(package)
    before = build_model(report)
    rows = report.frames[Source.ENCOUNTERS]
    rows.loc[len(rows)] = ["Payer", "Medicare", "Overall", 0.2, 100]
    report.frames[Source.ENCOUNTERS] = rows.iloc[::-1]
    after = build_model(report)
    pd.testing.assert_frame_equal(clinical_demand(before), clinical_demand(after))
    pd.testing.assert_frame_equal(rank_facilities(before), rank_facilities(after))
    assert after.clinical_summary.transfer_count.sum() == 40
