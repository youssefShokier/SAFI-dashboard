"""Single candidate profile and scoring page."""

import json

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from components.theme import page_header, section_label
from utils.cache import apply_filters


def _score_gauge(score: float) -> go.Figure:
    fig = go.Figure(
        go.Indicator(
            mode="gauge+number",
            value=score,
            number={"suffix": "/100", "font": {"size": 36}},
            gauge={
                "axis": {"range": [0, 100]},
                "bar": {"color": "#38C6E8", "thickness": 0.25},
                "bgcolor": "rgba(123,79,191,0.08)",
                "bordercolor": "rgba(123,79,191,0.3)",
                "steps": [
                    {"range": [0, 40], "color": "rgba(244,132,95,0.3)"},
                    {"range": [40, 70], "color": "rgba(80,96,200,0.3)"},
                    {"range": [70, 100], "color": "rgba(56,198,232,0.3)"},
                ],
            },
        )
    )
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        height=280,
        margin=dict(l=20, r=20, t=30, b=10),
    )
    return fig


def _render_json_list(title: str, raw_json: str, fields: list[tuple[str, str]]) -> None:
    st.markdown(f"**{title}**")
    try:
        items = json.loads(raw_json or "[]")
    except json.JSONDecodeError:
        items = []
    if not items:
        st.caption("No records")
        return
    for item in items:
        if not isinstance(item, dict):
            continue
        parts = [f"**{item.get(label_key, '')}**" for label_key, _ in fields if item.get(label_key)]
        st.markdown(" · ".join(parts) if parts else "—")
        for label, key in fields:
            val = item.get(key)
            if val and key not in [f[0] for f in fields[:1]]:
                st.caption(f"{label}: {val}")


def render_details_page(df: pd.DataFrame, filters: dict) -> None:
    page_header("Candidate Profile", "Full profile, score breakdown, and ranking", tag="03 — Intelligence Report")

    base = apply_filters(df, filters)
    if base.empty:
        st.info("No candidates available.")
        return

    options = base.sort_values("name")["application_id"].tolist()
    labels = {
        row["application_id"]: f"{row['name']} — {row['role']}"
        for _, row in base.sort_values("name").iterrows()
    }

    default = st.session_state.get("selected_candidate_id")
    if default not in options:
        default = options[0]

    selected = st.selectbox(
        "Select candidate",
        options=options,
        format_func=lambda x: labels.get(x, x),
        index=options.index(default),
        key="details_select",
    )
    st.session_state["selected_candidate_id"] = selected

    row = base[base["application_id"] == selected].iloc[0]

    col_left, col_right = st.columns([2, 1])

    with col_left:
        st.subheader(row["name"])
        st.markdown(f"**Role:** {row['role']} · **Work type:** {row['work_type']}")
        if row.get("is_duplicate_applicant"):
            st.warning("This applicant has submitted multiple applications.")

        c1, c2, c3 = st.columns(3)
        c1.markdown(f"**Email:** {row['email']}")
        c2.markdown(f"**Phone:** {row.get('phone', '—')}")
        c3.markdown(f"**City:** {row.get('city', '—')}")

        if row.get("linkedin"):
            st.markdown(f"**LinkedIn:** {row['linkedin']}")
        if row.get("portfolio"):
            st.markdown(f"**Portfolio:** {row['portfolio']}")

        st.markdown("---")
        st.markdown(f"**University:** {row.get('university', '—')}")
        st.markdown(f"**Major:** {row.get('major', '—')}")
        gpa = row.get("gpa")
        st.markdown(f"**GPA:** {gpa:.2f}" if pd.notna(gpa) else "**GPA:** —")
        st.markdown(f"**Graduation year:** {row.get('graduation_year', '—')}")

        st.markdown("---")
        _render_json_list(
            "Education",
            row.get("education_json", "[]"),
            [("institution", "institution"), ("Degree", "degree"), ("Field", "field"), ("GPA", "gpa"), ("Year", "graduationYear")],
        )
        _render_json_list(
            "Experience",
            row.get("experiences_json", "[]"),
            [("position", "position"), ("Company", "company"), ("Period", "startDate")],
        )

        if row.get("technical_skills"):
            section_label("Technical Skills")
            badges = "".join(
                f'<span class="safi-badge cyan">{s.strip()}</span>'
                for s in str(row["technical_skills"]).split(",")
                if s.strip()
            )
            st.markdown(badges, unsafe_allow_html=True)
        if row.get("soft_skills"):
            section_label("Soft Skills")
            badges = "".join(
                f'<span class="safi-badge purple">{s.strip()}</span>'
                for s in str(row["soft_skills"]).split(",")
                if s.strip()
            )
            st.markdown(badges, unsafe_allow_html=True)

        if row.get("languages_text"):
            st.markdown(f"**Languages:** {row['languages_text']}")

    with col_right:
        score = float(row.get("score", 0) or 0)
        st.plotly_chart(_score_gauge(score), use_container_width=True)

        st.markdown("**Score breakdown**")
        breakdown = [
            ("GPA (40%)", row.get("score_gpa", 0)),
            ("Experience (25%)", row.get("score_experience", 0)),
            ("Skills (20%)", row.get("score_skills", 0)),
            ("Completeness (15%)", row.get("score_completeness", 0)),
        ]
        for label, val in breakdown:
            st.progress(min(float(val or 0) / 100, 1.0), text=f"{label}: {val}")

        role_pool = base[base["role"] == row["role"]].sort_values("score", ascending=False)
        rank = list(role_pool["application_id"]).index(selected) + 1
        st.metric(f"Rank in {row['role']}", f"#{rank} of {len(role_pool)}")

        applied = pd.to_datetime(row.get("applied_at"), errors="coerce")
        st.markdown(f"**Applied:** {applied.strftime('%Y-%m-%d') if pd.notna(applied) else '—'}")
        st.markdown(f"**Availability:** {row.get('availability_date') or '—'}")

        if row.get("resume_filename"):
            st.markdown(f"**Resume:** `{row['resume_filename']}`")
        if row.get("cover_letter_filename"):
            st.markdown(f"**Cover letter:** `{row['cover_letter_filename']}`")
