"""Plotly views of already-ranked analytical results."""

import plotly.graph_objects as go  # type: ignore[import-untyped]
from pandas import DataFrame  # type: ignore[import-untyped]

from transferiq.visualization.formatting import number, short_name
from transferiq.visualization.theme import AMBER, BLUE, INDIGO, TEAL, style


def ranking(rows: DataFrame, *, facilities: bool = False) -> go.Figure:
    """Draw one bar per result using unique positions even for similar abbreviations."""
    label, metric = (
        ("receiving_facility_name", "reported_transfer_count")
        if facilities
        else ("mdc_description", "transfer_count")
    )
    names = rows[label].tolist()
    values = rows[metric].tolist()
    positions = list(range(len(names)))
    fig = go.Figure(
        go.Bar(
            x=values,
            y=positions,
            orientation="h",
            marker_color=TEAL if facilities else BLUE,
            text=[number(v) for v in values],
            textposition="outside",
            cliponaxis=False,
            customdata=names,
            hovertemplate="%{customdata}<br>%{x:,} transfers<extra></extra>",
        )
    )
    fig.update_yaxes(
        tickmode="array",
        tickvals=positions,
        ticktext=[short_name(s) for s in names],
        autorange="reversed",
        showgrid=False,
    )
    fig.update_xaxes(
        title="Published transfers" if facilities else "Transfers",
        rangemode="tozero",
        tickformat=",d",
        range=[0, max(values, default=0) * 1.35 or 1],
    )
    return style(fig, max(300, len(names) * 30 + 64))


def volume_rate(rows: DataFrame, *, height: int = 364) -> go.Figure:
    """Keep volume and published transfer rate on separate axes."""
    fig = go.Figure(
        go.Scatter(
            x=rows.transfer_count.tolist(),
            y=rows.transfer_rate.tolist(),
            customdata=rows.mdc_description.tolist(),
            mode="markers",
            marker={
                "size": 13,
                "color": TEAL,
                "opacity": 0.85,
                "line": {"width": 1, "color": "white"},
            },
            hovertemplate="%{customdata}<br>%{x:,} transfers<br>%{y:.2%} transfer rate<extra></extra>",
        )
    )
    fig.update_xaxes(title="Transfers", tickformat=",d", rangemode="tozero")
    fig.update_yaxes(title="Transfer rate", tickformat=".1%", rangemode="tozero")
    return style(fig, height)


def pareto(rows: DataFrame) -> go.Figure:
    """Show actual cumulative statewide shares, including sub-threshold selections."""
    positions = list(range(1, len(rows) + 1))
    names = rows.mdc_description.tolist()
    fig = go.Figure()
    fig.add_bar(
        x=positions,
        y=rows.transfer_count.tolist(),
        name="Transfers",
        marker_color=BLUE,
        customdata=names,
        hovertemplate="%{customdata}<br>%{y:,} transfers<extra></extra>",
    )
    fig.add_scatter(
        x=positions,
        y=rows.cumulative_transfer_share.tolist(),
        name="Cumulative share",
        mode="lines+markers",
        line_color=INDIGO,
        yaxis="y2",
        customdata=names,
        hovertemplate="%{customdata}<br>%{y:.1%} cumulative<extra></extra>",
    )
    fig.update_layout(
        yaxis2={
            "overlaying": "y",
            "side": "right",
            "tickformat": ".0%",
            "range": [0, 1.05],
            "tickmode": "array",
            "tickvals": [0, 0.2, 0.4, 0.6, 0.8, 1],
            "showgrid": False,
        }
    )
    fig.add_shape(
        type="line",
        xref="paper",
        x0=0,
        x1=1,
        yref="y2",
        y0=0.8,
        y1=0.8,
        line={"color": AMBER, "dash": "dot", "width": 1.5},
    )
    fig.update_xaxes(
        title="Categories ordered by volume",
        showgrid=False,
        dtick=1 if len(rows) <= 10 else 5,
    )
    fig.update_layout(
        yaxis_title="Transfers", yaxis_tickformat=",d", yaxis_rangemode="tozero"
    )
    return style(fig)
