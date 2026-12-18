"""Run the TransferIQ dashboards with Streamlit."""

import streamlit as st

from transferiq.ui.navigation import navigate

st.set_page_config(
    page_title="TransferIQ", page_icon=":material/swap_horiz:", layout="wide"
)
navigate()
