"""Reusable page headings, measures, chart panels and table downloads."""

from collections.abc import Sequence

import plotly.graph_objects as go  # type: ignore[import-untyped]
import streamlit as st
from pandas import DataFrame  # type: ignore[import-untyped]

from transferiq.models.datasets import AnalyticalModel
from transferiq.models.validation import Severity
from transferiq.ui.exports import export_csv
from transferiq.visualization.formatting import percentage_points


def heading(title: str, scope: str, model: AnalyticalModel) -> None:
    """Provide visible release, scope and source failure information."""
    st.html("""<style>
    .st-key-workspace {max-width: 1500px;margin:auto}
    .st-key-workspace h1 {letter-spacing:-.035em;font-size:clamp(1.7rem,3vw,2.3rem)}
    .st-key-workspace h3 {font-size:1.1rem;letter-spacing:-.015em}
    .st-key-workspace [data-testid="stMetric"] {background:#fff;border-top:3px solid #087F78}
    .st-key-workspace [data-testid="stMetricValue"] {font-weight:650;color:#102A43}
    .st-key-workspace [class*="st-key-panel_"] {background:#fff}
    .st-key-workspace h1 {padding:0 0 .2em}
    [data-testid="stMainBlockContainer"] {padding-top:4.6rem}
    </style>""")
    st.badge(
        f"California   ·   {model.release}",
        icon=":material/calendar_month:",
        color="blue",
    )
    st.title(title)
    st.caption(scope)
    for item in model.findings:
        if item.severity in (Severity.ERROR, Severity.CRITICAL):
            st.error(f"{item.source.value.title()} unavailable — {item.message}")


def metrics(items: Sequence[tuple[str, str, str]]) -> None:
    """Show metric definitions with each accessible value."""
    for column, (name, value, description) in zip(
        st.columns(len(items)), items, strict=True
    ):
        column.metric(name, value, help=description, border=True)


def chart(title: str, caption: str, figure: go.Figure, key: str) -> None:
    """Display a responsive figure with a visible clinical caption."""
    with st.container(border=True, key=f"panel_{key}"):
        st.subheader(title)
        st.caption(caption)
        st.plotly_chart(
            figure,
            theme=None,
            width="stretch",
            key=key,
            config={"displaylogo": False, "scrollZoom": False},
        )


def detail(rows: DataFrame, population: str, *, facilities: bool = False) -> None:
    """Render an accessible table and the matching unrounded download."""
    view = rows.copy()
    for field in [
        "transfer_share",
        "transfer_rate",
        "cumulative_transfer_share",
        "facility_share",
    ]:
        if field in view:
            view[field] = view[field].map(percentage_points)
    fields = {
        "mdc_description": "Clinical category",
        "receiving_facility_id": "Facility ID",
        "receiving_facility_name": "Receiving hospital",
        "transfer_count": "Transfers",
        "reported_transfer_count": "Published transfers",
        "transfer_rate": "Transfer rate",
        "transfer_share": "Statewide share",
        "cumulative_transfer_share": "Cumulative share",
        "facility_share": "Published share",
        "reported_mdc_count": "MDCs",
        "transfer_volume_rank": "Volume rank",
        "transfer_rate_rank": "Rate rank",
        "facility_rank": "Rank",
    }
    visible = [key for key in fields if key in view]
    st.dataframe(
        view[visible].rename(columns=fields),
        hide_index=True,
        width="stretch",
        height=min(400, 38 + 35 * len(view)),
        column_config={
            **{
                name: st.column_config.NumberColumn(format="%.2f%%")
                for name in (
                    "Transfer rate",
                    "Statewide share",
                    "Cumulative share",
                    "Published share",
                )
            },
            "Clinical category": st.column_config.TextColumn(width="large"),
            "Receiving hospital": st.column_config.TextColumn(width="large"),
        },
    )
    label = "facilities" if facilities else "clinical"
    st.download_button(
        f"Download {label} CSV",
        data=export_csv(rows, population=population),
        file_name=f"transferiq-{label}-{rows.release_id.iloc[0]}.csv",
        mime="text/csv",
        icon=":material/download:",
        on_click="ignore",
    )
