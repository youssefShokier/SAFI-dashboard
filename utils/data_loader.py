"""Cached data loading and bootstrap."""

from pathlib import Path

import pandas as pd
import streamlit as st

from database import db
from utils.data_cleaner import clean_dataframe, read_uploaded_file
from utils.scoring import apply_scores


@st.cache_data(ttl=60, show_spinner=False)
def load_applications() -> pd.DataFrame:
    df = db.load_all_applications()
    if df.empty:
        return df
    df["applied_at"] = pd.to_datetime(df["applied_at"], errors="coerce", utc=True)
    return apply_scores(df)


def bootstrap_if_needed(csv_path: Path) -> None:
    if db.count_applications() > 0:
        return
    if not csv_path.exists():
        return
    raw = pd.read_csv(csv_path)
    cleaned = clean_dataframe(raw)
    scored = apply_scores(cleaned)
    db.upsert_applications(scored, filename=csv_path.name)
    load_applications.clear()


def import_dataframe(df: pd.DataFrame, filename: str = "upload") -> tuple[pd.DataFrame, object]:
    cleaned = clean_dataframe(df)
    scored = apply_scores(cleaned)
    result = db.upsert_applications(scored, filename=filename)
    load_applications.clear()
    return scored, result


def reload_from_csv(csv_path: Path) -> tuple[pd.DataFrame, object]:
    db.clear_applications()
    load_applications.clear()
    raw = pd.read_csv(csv_path)
    return import_dataframe(raw, filename=csv_path.name)


def import_uploaded_file(uploaded_file) -> tuple[pd.DataFrame, object]:
    raw = read_uploaded_file(uploaded_file)
    return import_dataframe(raw, filename=uploaded_file.name)
