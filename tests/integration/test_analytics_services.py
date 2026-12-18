"""Verify source isolation and actual Excel-to-service handoffs."""

import pandas as pd
import pytest

from transferiq.analytics.data_quality import data_quality
from transferiq.analytics.demand import clinical_demand
from transferiq.analytics.facilities import facility_profile
from transferiq.analytics.outcomes import clinical_outcomes
from transferiq.analytics.overview import executive_overview
from transferiq.config.settings import Source
from transferiq.ingestion.sources import load_sources
from transferiq.models.datasets import UnavailableError
from transferiq.transformation.analytical_model import build_model

pytestmark = pytest.mark.integration


def test_inputs_unchanged(package):
    report = load_sources(package)
    original = {s: f.copy() for s, f in report.frames.items()}
    model = build_model(report)
    result = clinical_demand(model)
    result.loc[0, "transfer_count"] = 999
    assert result.transfer_count.item() == 999
    assert executive_overview(model).transfer_count == 40
    assert data_quality(model).differences["Sex"] is None
    for source, frame in original.items():
        pd.testing.assert_frame_equal(report.frames[source], frame)


def test_missing_demand(package):
    (package / Source.ENCOUNTERS.filename).unlink()
    model = build_model(load_sources(package))
    assert "transfer_count" not in clinical_outcomes(model)
    assert executive_overview(model).reported_transfer_count == 25
    with pytest.raises(UnavailableError):
        clinical_demand(model)


def test_missing_locations(package):
    (package / Source.LOCATIONS.filename).unlink()
    model = build_model(load_sources(package))
    assert executive_overview(model).reported_transfer_count is None
    assert clinical_outcomes(model).transfer_count.item() == 40
    with pytest.raises(UnavailableError):
        facility_profile(model, "123456789")
