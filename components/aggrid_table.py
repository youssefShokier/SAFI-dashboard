"""AgGrid table for candidates."""

import pandas as pd
import streamlit as st
from st_aggrid import AgGrid, GridOptionsBuilder, GridUpdateMode


def render_candidates_grid(df: pd.DataFrame, key: str = "candidates_grid") -> str | None:
    if df.empty:
        st.info("No candidates match the current filters.")
        return None

    display = df[
        [
            "application_id",
            "name",
            "email",
            "role",
            "university",
            "gpa",
            "graduation_year",
            "experience_count",
            "skills",
            "score",
            "applied_at",
            "work_type",
            "has_cover_letter",
        ]
    ].copy()
    display["applied_at"] = pd.to_datetime(display["applied_at"], errors="coerce").dt.strftime("%Y-%m-%d")
    display["gpa"] = display["gpa"].apply(lambda x: f"{x:.2f}" if pd.notna(x) else "—")
    display["skills"] = display["skills"].apply(lambda x: (str(x)[:60] + "…") if len(str(x)) > 60 else str(x))
    display["has_cover_letter"] = display["has_cover_letter"].map({1: "Yes", 0: "No", True: "Yes", False: "No"})
    display = display.rename(
        columns={
            "application_id": "ID",
            "name": "Name",
            "email": "Email",
            "role": "Role",
            "university": "University",
            "gpa": "GPA",
            "graduation_year": "Grad Year",
            "experience_count": "Experience",
            "skills": "Skills",
            "score": "Score",
            "applied_at": "Applied",
            "work_type": "Work Type",
            "has_cover_letter": "Cover Letter",
        }
    )

    gb = GridOptionsBuilder.from_dataframe(display)
    gb.configure_default_column(filterable=True, sortable=True, resizable=True)
    gb.configure_selection("single", use_checkbox=False)
    gb.configure_column("ID", hide=True)
    gb.configure_column("Skills", width=200)
    gb.configure_column("Score", type=["numericColumn"], width=90)

    grid_response = AgGrid(
        display,
        gridOptions=gb.build(),
        update_mode=GridUpdateMode.SELECTION_CHANGED,
        height=450,
        theme="alpine-dark",
        key=key,
        allow_unsafe_jscode=True,
    )

    selected = grid_response.get("selected_rows")
    if selected is not None and len(selected) > 0:
        row = selected.iloc[0] if hasattr(selected, "iloc") else selected[0]
        return row.get("ID") or row.get("application_id")
    return None
