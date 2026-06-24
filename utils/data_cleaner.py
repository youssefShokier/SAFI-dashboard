"""ETL: parse job application exports into a flat analytics schema."""

import json
import re
from io import BytesIO
from typing import Any

import pandas as pd

REQUIRED_COLUMNS = {
    "id",
    "first_name",
    "last_name",
    "email",
    "education",
    "desired_position",
}

JOB_APP_ALIASES = {
    "experience": "experiences",
    "desired position": "desired_position",
    "first name": "first_name",
    "last name": "last_name",
    "work type": "work_type",
    "technical skills": "technical_skills",
    "soft skills": "soft_skills",
    "created at": "created_at",
}


def _normalize_columns(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    out.columns = [
        str(c).strip().lower().replace(" ", "_").replace("-", "_")
        for c in out.columns
    ]
    for old, new in JOB_APP_ALIASES.items():
        key = old.replace(" ", "_")
        if key in out.columns and new not in out.columns:
            out = out.rename(columns={key: new})
    if "experience" in out.columns and "experiences" not in out.columns:
        out = out.rename(columns={"experience": "experiences"})
    return out


def _safe_json_loads(value: Any, default: Any = None) -> Any:
    if default is None:
        default = []
    if value is None or (isinstance(value, float) and pd.isna(value)):
        return default
    if isinstance(value, (list, dict)):
        return value
    text = str(value).strip()
    if not text or text in ("[]", "{}", "nan", "None"):
        return default
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        return default


def _parse_gpa(value: Any) -> float | None:
    if value is None or (isinstance(value, float) and pd.isna(value)):
        return None
    text = str(value).strip()
    if not text:
        return None
    match = re.search(r"(\d+\.?\d*)", text)
    if not match:
        return None
    gpa = float(match.group(1))
    if gpa > 4.0 and "/" in text:
        parts = text.split("/")
        if len(parts) == 2:
            try:
                num = float(re.search(r"(\d+\.?\d*)", parts[0]).group(1))
                denom = float(re.search(r"(\d+\.?\d*)", parts[1]).group(1))
                if denom > 0:
                    gpa = round((num / denom) * 4.0, 2)
            except (AttributeError, ValueError):
                pass
    return min(gpa, 4.0) if gpa <= 10 else None


def _parse_education(education_raw: Any) -> dict[str, Any]:
    items = _safe_json_loads(education_raw, [])
    if not items:
        return {
            "university": "",
            "major": "",
            "gpa": None,
            "graduation_year": "",
            "education_json": "[]",
        }
    primary = items[0] if isinstance(items, list) else items
    if not isinstance(primary, dict):
        return {"university": "", "major": "", "gpa": None, "graduation_year": ""}
    return {
        "university": str(primary.get("institution", "") or "").strip(),
        "major": str(primary.get("field", "") or "").strip(),
        "gpa": _parse_gpa(primary.get("gpa")),
        "graduation_year": str(primary.get("graduationYear", "") or "").strip(),
        "education_json": json.dumps(items, ensure_ascii=False),
    }


def _parse_experiences(experiences_raw: Any) -> dict[str, Any]:
    items = _safe_json_loads(experiences_raw, [])
    if not isinstance(items, list):
        items = []
    lines = []
    has_internship = False
    for exp in items:
        if not isinstance(exp, dict):
            continue
        company = str(exp.get("company", "") or "").strip()
        position = str(exp.get("position", "") or "").strip()
        start = str(exp.get("startDate", "") or "").strip()
        end = str(exp.get("endDate", "") or "").strip()
        desc = str(exp.get("description", "") or "").strip()
        line = " — ".join(p for p in [position, company, f"{start}–{end}" if start else ""] if p)
        if desc:
            line = f"{line}: {desc[:120]}"
        if line:
            lines.append(line)
        combined = f"{company} {position}".lower()
        if "intern" in combined:
            has_internship = True
    return {
        "experience_count": len(items),
        "experience_text": " | ".join(lines),
        "has_internship": has_internship,
        "experiences_json": json.dumps(items, ensure_ascii=False),
    }


def _parse_skills(technical_raw: Any, soft_raw: Any) -> dict[str, str]:
    technical = _safe_json_loads(technical_raw, [])
    soft = _safe_json_loads(soft_raw, [])
    tech_list = [str(s).strip() for s in technical if str(s).strip()] if isinstance(technical, list) else []
    soft_list = [str(s).strip() for s in soft if str(s).strip()] if isinstance(soft, list) else []
    merged = tech_list + soft_list
    return {
        "technical_skills": ", ".join(tech_list),
        "soft_skills": ", ".join(soft_list),
        "skills": ", ".join(merged),
    }


def _parse_languages(languages_raw: Any) -> dict[str, str]:
    items = _safe_json_loads(languages_raw, [])
    if not isinstance(items, list):
        items = []
    parts = []
    for lang in items:
        if isinstance(lang, dict):
            name = str(lang.get("language", "") or "").strip()
            level = str(lang.get("proficiency", "") or "").strip()
            if name:
                parts.append(f"{name} ({level})" if level else name)
    return {
        "languages_text": ", ".join(parts),
        "languages_json": json.dumps(items, ensure_ascii=False),
    }


def transform_job_applications_row(row: pd.Series) -> dict[str, Any]:
    edu = _parse_education(row.get("education"))
    exp = _parse_experiences(row.get("experiences"))
    skills = _parse_skills(row.get("technical_skills"), row.get("soft_skills"))
    langs = _parse_languages(row.get("languages"))

    first = str(row.get("first_name", "") or "").strip()
    last = str(row.get("last_name", "") or "").strip()
    resume = str(row.get("resume_filename", "") or "").strip()
    cover = str(row.get("cover_letter_filename", "") or "").strip()

    return {
        "application_id": str(row.get("id", "") or "").strip(),
        "name": f"{first} {last}".strip(),
        "email": str(row.get("email", "") or "").strip().lower(),
        "phone": str(row.get("phone", "") or "").strip(),
        "gender": str(row.get("gender", "") or "").strip(),
        "nationality": str(row.get("nationality", "") or "").strip(),
        "city": str(row.get("city", "") or "").strip(),
        "state": str(row.get("state", "") or "").strip(),
        "address": str(row.get("address", "") or "").strip(),
        "linkedin": str(row.get("linkedin", "") or "").strip(),
        "portfolio": str(row.get("portfolio", "") or "").strip(),
        "role": str(row.get("desired_position", "") or "").strip(),
        "work_type": str(row.get("work_type", "") or "").strip(),
        "university": edu["university"],
        "major": edu["major"],
        "gpa": edu["gpa"],
        "graduation_year": edu["graduation_year"],
        "experience_count": exp["experience_count"],
        "experience_text": exp["experience_text"],
        "has_internship": exp["has_internship"],
        "skills": skills["skills"],
        "technical_skills": skills["technical_skills"],
        "soft_skills": skills["soft_skills"],
        "languages_text": langs["languages_text"],
        "education_json": edu.get("education_json", "[]"),
        "experiences_json": exp["experiences_json"],
        "languages_json": langs["languages_json"],
        "has_resume": bool(resume),
        "has_cover_letter": bool(cover),
        "resume_filename": resume,
        "cover_letter_filename": cover,
        "availability_date": str(row.get("availability_date", "") or "").strip(),
        "applied_at": str(row.get("created_at", "") or "").strip(),
    }


def is_job_application_format(df: pd.DataFrame) -> bool:
    cols = set(_normalize_columns(df).columns)
    return bool(cols & {"education", "technical_skills"}) or (
        "first_name" in cols and "desired_position" in cols
    )


def validate_columns(df: pd.DataFrame) -> tuple[bool, list[str]]:
    cols = set(_normalize_columns(df).columns)
    if is_job_application_format(df):
        missing = REQUIRED_COLUMNS - cols
        return len(missing) == 0, sorted(missing)
    legacy_required = {"name", "email", "university"}
    missing = legacy_required - cols
    return len(missing) == 0, sorted(missing)


def clean_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    df = _normalize_columns(df)
    if is_job_application_format(df):
        records = [transform_job_applications_row(row) for _, row in df.iterrows()]
        out = pd.DataFrame(records)
    else:
        out = df.copy()
        if "application_id" not in out.columns and "id" in out.columns:
            out = out.rename(columns={"id": "application_id"})
        if "role" not in out.columns and "status" in out.columns:
            out = out.rename(columns={"status": "role"})

    out["email"] = out["email"].fillna("").astype(str).str.strip().str.lower()
    email_counts = out["email"].value_counts()
    out["is_duplicate_applicant"] = out["email"].map(lambda e: int(email_counts.get(e, 0) > 1))

    for col in ["gpa", "experience_count", "has_internship", "has_resume", "has_cover_letter", "score"]:
        if col not in out.columns:
            if col in ("experience_count",):
                out[col] = 0
            elif col in ("has_internship", "has_resume", "has_cover_letter", "is_duplicate_applicant"):
                out[col] = 0
            elif col == "score":
                out[col] = 0.0
            else:
                out[col] = None

    out["applied_at"] = pd.to_datetime(out["applied_at"], errors="coerce", utc=True)
    for col in ["gpa"]:
        if col in out.columns:
            out[col] = pd.to_numeric(out[col], errors="coerce")
    string_cols = [
        "availability_date", "graduation_year", "phone", "role", "work_type",
        "university", "major", "resume_filename", "cover_letter_filename",
    ]
    for col in string_cols:
        if col in out.columns:
            out[col] = out[col].fillna("").astype(str).replace("nan", "")
    return out


def read_uploaded_file(uploaded_file) -> pd.DataFrame:
    name = uploaded_file.name.lower()
    data = uploaded_file.getvalue()
    if name.endswith(".csv"):
        return pd.read_csv(BytesIO(data))
    if name.endswith((".xlsx", ".xls")):
        return pd.read_excel(BytesIO(data))
    raise ValueError("Unsupported file type. Use CSV or XLSX.")
