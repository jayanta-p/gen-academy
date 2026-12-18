"""Register the two implemented dashboard pages."""

import logging
from pathlib import Path

import streamlit as st

from transferiq.config.settings import RELEASE
from transferiq.models.datasets import DataIntegrityError

PAGES = Path(__file__).resolve().parents[1] / "pages"


def navigate() -> None:
    """Keep page navigation available even when sources are unavailable."""
    overview = st.Page(
        PAGES / "executive_overview.py",
        title="Executive Overview",
        icon=":material/dashboard:",
        default=True,
    )
    quality = st.Page(
        PAGES / "methodology.py",
        title="Data Quality & Methodology",
        icon=":material/fact_check:",
        url_path="methodology",
    )
    active = st.navigation([overview, quality], position="hidden")
    with st.sidebar:
        st.html("""<div style="display:flex;align-items:center;gap:11px;margin-bottom:8px">
        <span aria-hidden="true" style="display:inline-grid;place-items:center;background:#69dfcb;color:#102a43;width:36px;height:36px;border-radius:10px;font-size:26px">⇄</span>
        <strong style="font-size:1.55rem;letter-spacing:-.8px;color:#fff">Transfer<span style="color:#69dfcb">IQ</span></strong></div>""")
        st.caption("Hospital Transfer Intelligence Platform")
        st.divider()
        st.page_link(overview)
        st.page_link(quality)
        st.divider()
    try:
        active.run()
    except DataIntegrityError:
        logging.getLogger(__name__).error("Dashboard data integrity check failed")
        st.error(
            "The release could not be reconciled. Verify the source files before retrying."
        )
    with st.sidebar:
        st.caption(f"California · {RELEASE}  \nHCAI Patient Discharge Data")
    st.divider()
    st.caption(
        "Retrospective research and operational planning only. Aggregate observations cannot guide individual clinical decisions or establish hospital quality."
    )
