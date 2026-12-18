"""Verify the data and units consumed by Plotly."""

import pytest

from transferiq.analytics.demand import clinical_demand
from transferiq.analytics.facilities import rank_facilities
from transferiq.visualization.charts import pareto, ranking, volume_rate

pytestmark = pytest.mark.integration


def test_clinical_figures(ranked_model):
    rows = clinical_demand(ranked_model)
    fig = ranking(rows)
    assert list(fig.data[0].x) == [40, 40, 20]
    assert list(fig.data[0].customdata) == ["A", "B", "C"]
    assert fig.layout.yaxis.autorange == "reversed"
    fig = volume_rate(rows)
    assert fig.layout.yaxis.tickformat == ".1%"
    assert list(fig.data[0].y) == [0.02, 0.04, 0.01]
    assert "transfer rate" in fig.data[0].hovertemplate


def test_pareto_data(ranked_model):
    fig = pareto(clinical_demand(ranked_model))
    assert list(fig.data[1].y) == [0.4, 0.8, 1]
    assert fig.layout.shapes[0].y0 == 0.8
    assert fig.layout.shapes[0].yref == "y2"
    assert fig.layout.yaxis2.tickformat == ".0%"
    assert 0.8 in fig.layout.yaxis2.tickvals
    assert fig.layout.yaxis.title.text == "Transfers"


def test_facility_plot(ranked_model):
    fig = ranking(rank_facilities(ranked_model), facilities=True)
    assert list(fig.data[0].customdata) == ["Hospital", "Facility"]
    assert list(fig.data[0].x) == [50, 50]
