"""Executive landing page for named clinical demand and published receiving activity."""

import streamlit as st

from transferiq.analytics.demand import clinical_demand, pareto_prefix
from transferiq.analytics.facilities import rank_facilities
from transferiq.analytics.overview import executive_overview
from transferiq.models.datasets import AnalyticalModel
from transferiq.models.filters import Scope
from transferiq.ui.cache import current_model
from transferiq.ui.components import chart, detail, heading, metrics
from transferiq.ui.filters import dashboard_filters
from transferiq.visualization.charts import pareto, ranking, volume_rate
from transferiq.visualization.formatting import number


def _clinical(model: AnalyticalModel, scope: Scope, n: int, population: str) -> None:
    rows = clinical_demand(model, scope)
    leaders = clinical_demand(model, scope, top_n=n)
    first = rows.iloc[0]
    crossing = pareto_prefix(model, scope)
    message = (
        f"Leading category · {first.mdc_description} — {number(first.transfer_count)} transfers "
        f"({number(first.transfer_share, 1, percent=True)} of named MDC transfers)."
    )
    st.info(message, icon=":material/insights:")
    volume_chart = ranking(leaders)
    left, right = st.columns(2)
    with left:
        chart(
            "Leading clinical categories",
            f"Top {len(leaders)} by published volume"
            + (" · Tie at cutoff" if leaders.attrs["cutoff_tie"] else ""),
            volume_chart,
            "demand",
        )
    with right:
        chart(
            "Volume vs. transfer rate",
            "One point per selected clinical category",
            volume_rate(rows, height=volume_chart.layout.height),
            "rates",
        )
    caption = "Bars show transfers. The line tracks cumulative statewide share. The dotted line marks 80%."
    if crossing is not None:
        caption += f" The first {crossing} categories reach that threshold."
    else:
        caption += " The selection does not reach that threshold."
    chart("Transfer concentration", caption, pareto(rows), "pareto")
    with st.expander("Clinical details and CSV", expanded=True):
        st.caption(
            "All selected categories · Contributions use statewide named MDC transfers. CSV rates and shares are proportions."
        )
        detail(rows, population)


def _receiving(model: AnalyticalModel, scope: Scope, n: int, population: str) -> None:
    leaders = rank_facilities(model, scope, top_n=n)
    if leaders.empty:
        st.info(
            "No receiving activity was published for this selection. Counts are unavailable."
        )
        return
    chart(
        "Leading receiving hospitals",
        f"Top {len(leaders)} by published activity"
        + (" · Tie at cutoff" if leaders.attrs["cutoff_tie"] else ""),
        ranking(leaders, facilities=True),
        "facilities",
    )
    with st.expander("Receiving facility details and CSV"):
        st.caption(
            "All reporting hospitals in scope · Shares use published counts only. CSV shares are proportions."
        )
        detail(rank_facilities(model, scope), population, facilities=True)


def render() -> None:
    """Apply scope once and leave unrelated views usable on partial releases."""
    model = current_model()
    scope, n = dashboard_filters(model)
    population = "All named MDCs" if scope.mdcs is None else " | ".join(scope.mdcs)
    heading("Executive Overview", population or "No categories selected", model)
    if scope.mdcs == ():
        st.info("Select one or more clinical categories or reset filters to view all.")
        return
    if model.demand is None and model.locations is None:
        st.warning(
            "Clinical and receiving summaries are unavailable. Review Data Quality & Methodology."
        )
        return
    k = executive_overview(model, scope)
    metrics(
        [
            (
                "Published MDC transfers",
                number(k.transfer_count),
                "Overall clinical counts in scope. Demographic summaries are excluded.",
            ),
            (
                "Clinical categories",
                number(k.named_mdc_count),
                "Distinct named major diagnostic categories (MDCs) in scope.",
            ),
            (
                "Top three contribution",
                number(k.top_three_share, 1, percent=True),
                "Top three selected categories divided by statewide named transfers.",
            ),
        ]
    )
    if model.demand is not None:
        st.caption(
            "Counts describe encounters. Demographic summaries differ from the named MDC total. See Data Quality & Methodology."
        )
        _clinical(model, scope, n, population)
    st.header("Receiving activity")
    metrics(
        [
            (
                "Receiving facilities",
                number(k.reported_facility_count),
                "Distinct receiving IDs with published records in scope.",
            ),
            (
                "Published facility transfers",
                number(k.reported_transfer_count),
                "Sum of published facility and MDC combinations only.",
            ),
            (
                "Facility publication ratio",
                number(k.facility_publication_ratio, 1, percent=True),
                "Published receiving counts divided by selected clinical transfers. Population equivalence is unverified.",
            ),
        ]
    )
    st.caption(
        f"Published facility data represents {number(k.represented_mdc_count)} of {number(k.named_mdc_count)} selected MDCs. The threshold is 25 transfers per hospital and MDC. Missing rows cannot establish zero activity or clinical capability."
    )
    if model.locations is not None:
        _receiving(model, scope, n, population)


with st.container(key="workspace"):
    render()
