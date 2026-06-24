"""Composite candidate scoring (0–100)."""

import pandas as pd


def _gpa_score(gpa: float | None) -> float:
    if gpa is None or pd.isna(gpa):
        return 0.0
    return min(float(gpa) / 4.0, 1.0) * 100


def _experience_score(count: int, has_internship: bool) -> float:
    base = min(int(count or 0) * 25, 100)
    if has_internship:
        base = min(base + 20, 100)
    return float(base)


def _skills_score(technical_skills: str) -> float:
    if not technical_skills or (isinstance(technical_skills, float) and pd.isna(technical_skills)):
        return 0.0
    count = len([s for s in str(technical_skills).split(",") if s.strip()])
    return min(count * 8, 100)


def _completeness_score(row: pd.Series) -> float:
    points = 0
    if row.get("has_resume"):
        points += 30
    if row.get("has_cover_letter"):
        points += 25
    if str(row.get("linkedin", "")).strip():
        points += 25
    if str(row.get("portfolio", "")).strip():
        points += 20
    return float(points)


def score_row(row: pd.Series) -> dict[str, float]:
    gpa = _gpa_score(row.get("gpa"))
    exp = _experience_score(row.get("experience_count", 0), bool(row.get("has_internship")))
    skills = _skills_score(row.get("technical_skills", ""))
    complete = _completeness_score(row)
    total = gpa * 0.40 + exp * 0.25 + skills * 0.20 + complete * 0.15
    return {
        "score": round(total, 1),
        "score_gpa": round(gpa, 1),
        "score_experience": round(exp, 1),
        "score_skills": round(skills, 1),
        "score_completeness": round(complete, 1),
    }


def apply_scores(df: pd.DataFrame) -> pd.DataFrame:
    if df.empty:
        return df
    out = df.copy()
    scores = out.apply(score_row, axis=1, result_type="expand")
    for col in scores.columns:
        out[col] = scores[col]
    out["score"] = scores["score"]
    return out
