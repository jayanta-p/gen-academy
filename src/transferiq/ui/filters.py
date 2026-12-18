"""Session-specific selections for the executive dashboard."""

import streamlit as st

from transferiq.models.datasets import AnalyticalModel
from transferiq.models.filters import Scope


def _reset() -> None:
    st.session_state["population"] = "All categories"
    st.session_state["selected_mdcs"] = []
    st.session_state["top_n"] = 10


def dashboard_filters(model: AnalyticalModel) -> tuple[Scope, int]:
    """Keep a deliberate empty selection distinct from the full release."""
    names = model.mdc_dimension.mdc_description.tolist()
    with st.sidebar:
        st.markdown("**Clinical scope**")
        mode = st.radio(
            "Category selection",
            ["All categories", "Select categories"],
            key="population",
            label_visibility="collapsed",
        )
        scope = Scope()
        if mode == "Select categories":
            previous = st.session_state.get("selected_mdcs", [])
            if any(item not in names for item in previous):
                st.session_state["selected_mdcs"] = [
                    item for item in previous if item in names
                ]
            chosen = st.multiselect(
                "Major diagnostic categories",
                names,
                key="selected_mdcs",
                placeholder="Choose one or more",
            )
            scope = Scope(tuple(chosen))
        count = st.selectbox(
            "Ranking rows",
            [5, 10, 15, 25],
            index=1,
            key="top_n",
            help="Limits ranking charts only. Tables and exports include the entire selected population.",
        )
        st.button(
            "Reset filters",
            icon=":material/restart_alt:",
            on_click=_reset,
            width="stretch",
        )
        st.divider()
    return scope, int(count)
