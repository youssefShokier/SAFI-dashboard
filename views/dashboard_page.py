"""Dashboard overview page."""

import pandas as pd
import streamlit as st

from components.charts import (
    chart_applications_over_time,
    chart_cities,
    chart_gender,
    chart_gpa_histogram,
    chart_graduation_year,
    chart_majors,
    chart_role_distribution,
    chart_skills_frequency,
    chart_universities,
    chart_work_type,
)
from components.kpi_cards import render_kpi_row
from components.theme import brand_footer, page_header, section_label
from utils.cache import apply_filters


def _top_university(df: pd.DataFrame) -> str:
    if df.empty or df["university"].replace("", pd.NA).dropna().empty:
        return "—"
    return str(df["university"].replace("", pd.NA).dropna().mode().iloc[0])


def _cover_letter_rate(df: pd.DataFrame) -> str:
    if df.empty:
        return "0%"
    rate = df["has_cover_letter"].astype(bool).mean() * 100
    return f"{rate:.0f}%"


def _remote_hybrid_split(df: pd.DataFrame) -> str:
    if df.empty:
        return "—"
    remote = (df["work_type"] == "remote").sum()
    hybrid = (df["work_type"] == "hybrid").sum()
    return f"{remote}R / {hybrid}H"


def render_dashboard_page(df: pd.DataFrame, filters: dict) -> None:
    page_header(
        "Intelligence",
        "Overview of internship job applications — ancient wisdom, digital future",
        tag="01 — Analytics Dashboard",
    )

    filtered = apply_filters(df, filters)

    avg_gpa = filtered["gpa"].dropna().mean()
    avg_gpa_str = f"{avg_gpa:.2f}" if pd.notna(avg_gpa) else "—"

    section_label("Key Metrics")
    render_kpi_row(
        [
            ("Total Applications", str(len(filtered)), None, True),
            ("Unique Candidates", str(filtered["email"].nunique()), None, False),
            ("Average GPA", avg_gpa_str, None, False),
            ("Top University", _top_university(filtered), None, False),
            ("Cover Letter Rate", _cover_letter_rate(filtered), None, True),
            ("Remote / Hybrid", _remote_hybrid_split(filtered), None, False),
        ]
    )

    section_label("Application Trends")
    col1, col2 = st.columns(2)
    with col1:
        st.plotly_chart(chart_applications_over_time(filtered), use_container_width=True)
    with col2:
        st.plotly_chart(chart_role_distribution(filtered), use_container_width=True)

    section_label("Work & Education")
    col3, col4 = st.columns(2)
    with col3:
        st.plotly_chart(chart_work_type(filtered), use_container_width=True)
    with col4:
        st.plotly_chart(chart_universities(filtered), use_container_width=True)

    col5, col6 = st.columns(2)
    with col5:
        st.plotly_chart(chart_majors(filtered), use_container_width=True)
    with col6:
        st.plotly_chart(chart_gpa_histogram(filtered), use_container_width=True)

    section_label("Skills & Demographics")
    col7, col8 = st.columns(2)
    with col7:
        st.plotly_chart(chart_skills_frequency(filtered), use_container_width=True)
    with col8:
        st.plotly_chart(chart_cities(filtered), use_container_width=True)

    col9, col10 = st.columns(2)
    with col9:
        st.plotly_chart(chart_gender(filtered), use_container_width=True)
    with col10:
        st.plotly_chart(chart_graduation_year(filtered), use_container_width=True)

    brand_footer()
