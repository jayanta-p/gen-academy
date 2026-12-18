"""Shared chart colors and responsive margins."""

import plotly.graph_objects as go  # type: ignore[import-untyped]

BLUE = "#1769AA"
TEAL = "#087F78"
INDIGO = "#5446A8"
NAVY = "#102A43"
GRID = "#E3EBF3"
AMBER = "#945000"


def style(figure: go.Figure, height: int = 330) -> go.Figure:
    """Keep trace-specific ranges and units while applying the dashboard palette."""
    figure.update_layout(
        height=height,
        margin={"l": 6, "r": 12, "t": 18, "b": 6},
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font={"family": "Arial, sans-serif", "size": 12, "color": NAVY},
        hoverlabel={"bgcolor": NAVY, "font_color": "white", "align": "left"},
        showlegend=False,
        bargap=0.34,
    )
    figure.update_xaxes(automargin=True, gridcolor=GRID, zeroline=False)
    figure.update_yaxes(automargin=True, gridcolor=GRID, zeroline=False)
    return figure
