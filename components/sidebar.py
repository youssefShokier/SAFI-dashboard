"""Sidebar navigation and global filters."""

from pathlib import Path

import pandas as pd
import streamlit as st
from streamlit_option_menu import option_menu

from utils.cache import apply_filters

LOGO_PATH = Path(__file__).resolve().parent.parent / "assets" / "logo.png"


def render_sidebar(df: pd.DataFrame) -> tuple[str, dict]:
    with st.sidebar:
        if LOGO_PATH.exists():
            st.image(str(LOGO_PATH), width=72)
        st.markdown("### SAFI Intelligence")
        st.caption("Intern Applications · Data UI")

        page_options = ["Dashboard", "Candidates", "Candidate Details", "Upload Data"]
        current = st.session_state.get("current_page", "Dashboard")
        default_index = page_options.index(current) if current in page_options else 0
        manual = st.session_state.pop("nav_manual_index", None)

        page = option_menu(
            menu_title=None,
            options=page_options,
            icons=["bar-chart-fill", "people-fill", "person-badge", "cloud-upload-fill"],
            default_index=default_index,
            manual_select=manual,
            styles={
                "container": {"padding": "0", "background-color": "transparent"},
                "icon": {"color": "#38C6E8", "font-size": "16px"},
                "nav-link": {
                    "font-family": "'Rajdhani', sans-serif",
                    "font-size": "15px",
                    "font-weight": "500",
                    "color": "#E8E0FF",
                    "margin": "4px 0",
                    "border-radius": "8px",
                    "letter-spacing": "0.04em",
                },
                "nav-link-selected": {
                    "background": "linear-gradient(135deg, #F4845F, #F26B9A, #7B4FBF, #38C6E8)",
                    "color": "white",
                    "font-weight": "600",
                },
            },
        )

        st.divider()
        st.markdown(
            '<span style="font-family:Space Mono,monospace;font-size:0.65rem;'
            'letter-spacing:0.2em;color:#9B59D0;text-transform:uppercase;">Global Filters</span>',
            unsafe_allow_html=True,
        )

        roles = sorted(df["role"].dropna().unique()) if not df.empty else []
        work_types = sorted(df["work_type"].dropna().unique()) if not df.empty else []
        universities = sorted([u for u in df["university"].dropna().unique() if u]) if not df.empty else []

        selected_roles = st.multiselect("Role", roles, key="filter_roles")
        selected_work = st.multiselect("Work Type", work_types, key="filter_work")
        selected_unis = st.multiselect("University", universities, key="filter_unis")

        date_range = (None, None)
        if not df.empty and df["applied_at"].notna().any():
            applied = pd.to_datetime(df["applied_at"], errors="coerce", utc=True).dropna()
            if not applied.empty:
                min_d = applied.min().date()
                max_d = applied.max().date()
                picked = st.date_input("Applied Date Range", value=(min_d, max_d), key="filter_dates")
                if isinstance(picked, tuple) and len(picked) == 2:
                    date_range = picked

        filtered = apply_filters(
            df,
            {
                "roles": selected_roles,
                "work_types": selected_work,
                "universities": selected_unis,
                "date_range": date_range,
            },
        )

        st.divider()
        c1, c2 = st.columns(2)
        with c1:
            st.metric("Applications", len(filtered))
        with c2:
            st.metric("Candidates", filtered["email"].nunique() if not filtered.empty else 0)

        filters = {
            "roles": selected_roles,
            "work_types": selected_work,
            "universities": selected_unis,
            "date_range": date_range,
        }

    return page, filters
