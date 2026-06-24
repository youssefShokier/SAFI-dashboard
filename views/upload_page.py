"""Upload and reload data page."""

from pathlib import Path

import pandas as pd
import streamlit as st

from components.theme import page_header
from database import db
from utils.data_cleaner import clean_dataframe, validate_columns
from utils.data_loader import import_uploaded_file, load_applications, reload_from_csv


def render_upload_page(root: Path) -> None:
    page_header("Data Import", "Import CSV/XLSX or reload from the source file", tag="04 — Data Pipeline")

    csv_path = root / "job_applications_rows.csv"

    tab_upload, tab_reload, tab_history = st.tabs(["Upload File", "Reload Source CSV", "Upload History"])

    with tab_upload:
        uploaded = st.file_uploader("Upload CSV or XLSX", type=["csv", "xlsx", "xls"])
        if uploaded:
            try:
                from utils.data_cleaner import read_uploaded_file

                raw = read_uploaded_file(uploaded)
                valid, missing = validate_columns(raw)
                if not valid:
                    st.error(f"Missing required columns: {', '.join(missing)}")
                else:
                    preview = clean_dataframe(raw)
                    st.success(f"Parsed {len(preview)} rows successfully.")
                    st.dataframe(preview.head(20), use_container_width=True)

                    if st.button("Save to database", type="primary"):
                        _, result = import_uploaded_file(uploaded)
                        st.success(
                            f"Import complete — added: {result.added}, "
                            f"updated: {result.updated}, skipped: {result.skipped}"
                        )
                        if result.errors:
                            st.warning(f"{len(result.errors)} row(s) had errors.")
                        st.rerun()
            except Exception as exc:
                st.error(f"Failed to read file: {exc}")

    with tab_reload:
        st.markdown(f"Reload all data from `{csv_path.name}` (replaces current database).")
        if not csv_path.exists():
            st.error("Source CSV not found.")
        elif st.button("Reload from source CSV", type="primary"):
            _, result = reload_from_csv(csv_path)
            st.success(
                f"Reloaded — added: {result.added}, updated: {result.updated}, skipped: {result.skipped}"
            )
            st.rerun()

    with tab_history:
        history = db.get_upload_history()
        if history.empty:
            st.info("No upload history yet.")
        else:
            st.dataframe(history, use_container_width=True)

    st.divider()
    df = load_applications()
    st.metric("Applications in database", len(df))
