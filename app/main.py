"""Main application router and session state."""

from pathlib import Path

import streamlit as st

from components.sidebar import render_sidebar
from components.theme import apply_theme
from utils.data_loader import bootstrap_if_needed, load_applications

ROOT = Path(__file__).resolve().parent.parent


def init_session_state() -> None:
    defaults = {
        "current_page": "Dashboard",
        "selected_candidate_id": None,
        "filters": {},
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def run() -> None:
    st.set_page_config(
        page_title="SAFI Intelligence — Intern Analytics",
        page_icon="assets/logo.png",
        layout="wide",
        initial_sidebar_state="expanded",
    )
    apply_theme()
    init_session_state()
    bootstrap_if_needed(ROOT / "job_applications_rows.csv")

    df = load_applications()
    if df.empty:
        st.warning("No application data found. Upload a CSV on the Upload Data page.")
        from views.upload_page import render_upload_page

        render_upload_page(ROOT)
        return

    page, filters = render_sidebar(df)
    st.session_state["filters"] = filters
    st.session_state["current_page"] = page

    if page == "Dashboard":
        from views.dashboard_page import render_dashboard_page

        render_dashboard_page(df, filters)
    elif page == "Candidates":
        from views.candidates_page import render_candidates_page

        render_candidates_page(df, filters)
    elif page == "Candidate Details":
        from views.details_page import render_details_page

        render_details_page(df, filters)
    elif page == "Upload Data":
        from views.upload_page import render_upload_page

        render_upload_page(ROOT)
