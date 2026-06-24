"""Candidates table page with filters and export."""

import pandas as pd
import streamlit as st

from components.aggrid_table import render_candidates_grid
from components.theme import page_header, section_label
from utils.cache import apply_filters


def _filter_candidates(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()

    search = st.session_state.get("cand_search", "").strip().lower()
    if search:
        mask = (
            out["name"].str.lower().str.contains(search, na=False)
            | out["email"].str.lower().str.contains(search, na=False)
            | out["skills"].str.lower().str.contains(search, na=False)
        )
        out = out[mask]

    gpa_range = st.session_state.get("cand_gpa_range")
    if gpa_range and len(gpa_range) == 2:
        lo, hi = gpa_range
        gpa = out["gpa"].fillna(0)
        out = out[(gpa >= lo) & (gpa <= hi)]

    grad_years = st.session_state.get("cand_grad_years") or []
    if grad_years:
        out = out[out["graduation_year"].isin(grad_years)]

    roles = st.session_state.get("cand_roles") or []
    if roles:
        out = out[out["role"].isin(roles)]

    work_types = st.session_state.get("cand_work_types") or []
    if work_types:
        out = out[out["work_type"].isin(work_types)]

    if st.session_state.get("cand_cover_only"):
        out = out[out["has_cover_letter"].astype(bool)]

    return out


def render_candidates_page(df: pd.DataFrame, filters: dict) -> None:
    page_header("Candidates", "Search, filter, and export applicant data", tag="02 — Candidate Pool")

    base = apply_filters(df, filters)

    section_label("Filters & Search")
    with st.expander("Advanced Filters", expanded=True):
        c1, c2, c3 = st.columns(3)
        with c1:
            st.text_input("Search name / email / skills", key="cand_search")
            gpa_vals = base["gpa"].dropna()
            if not gpa_vals.empty:
                st.slider(
                    "GPA range",
                    min_value=0.0,
                    max_value=4.0,
                    value=(float(gpa_vals.min()), float(gpa_vals.max())),
                    step=0.1,
                    key="cand_gpa_range",
                )
        with c2:
            grad_options = sorted([y for y in base["graduation_year"].dropna().unique() if y])
            st.multiselect("Graduation year", grad_options, key="cand_grad_years")
            st.multiselect("Role", sorted(base["role"].dropna().unique()), key="cand_roles")
        with c3:
            st.multiselect("Work type", sorted(base["work_type"].dropna().unique()), key="cand_work_types")
            st.checkbox("Has cover letter only", key="cand_cover_only")

    filtered = _filter_candidates(base)
    st.caption(f"Showing {len(filtered)} applications")

    selected_id = render_candidates_grid(filtered)
    if selected_id:
        st.session_state["selected_candidate_id"] = selected_id
        if st.button("View Selected Candidate Details"):
            st.session_state["selected_candidate_id"] = selected_id
            st.session_state["current_page"] = "Candidate Details"
            st.session_state["nav_manual_index"] = 2
            st.rerun()

    if not filtered.empty:
        export_cols = [
            "name", "email", "role", "university", "major", "gpa",
            "graduation_year", "experience_count", "skills", "score",
            "work_type", "city", "applied_at",
        ]
        export_df = filtered[[c for c in export_cols if c in filtered.columns]].copy()
        export_df["applied_at"] = pd.to_datetime(export_df["applied_at"], errors="coerce").dt.strftime("%Y-%m-%d")
        st.download_button(
            "Download CSV",
            data=export_df.to_csv(index=False).encode("utf-8"),
            file_name="safi_candidates_export.csv",
            mime="text/csv",
        )
