"""Filter helpers shared across pages."""

import pandas as pd


def apply_filters(df: pd.DataFrame, filters: dict) -> pd.DataFrame:
    if df.empty:
        return df
    out = df.copy()

    roles = filters.get("roles") or []
    if roles:
        out = out[out["role"].isin(roles)]

    work_types = filters.get("work_types") or []
    if work_types:
        out = out[out["work_type"].isin(work_types)]

    universities = filters.get("universities") or []
    if universities:
        out = out[out["university"].isin(universities)]

    date_range = filters.get("date_range")
    if date_range and len(date_range) == 2:
        start, end = date_range
        if start and end:
            applied = pd.to_datetime(out["applied_at"], errors="coerce", utc=True)
            out = out[(applied >= pd.Timestamp(start, tz="UTC")) & (applied <= pd.Timestamp(end, tz="UTC"))]

    return out
