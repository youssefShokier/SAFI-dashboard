"""SQLite persistence layer."""

import sqlite3
from pathlib import Path

import pandas as pd

from database.models import UploadResult

DB_PATH = Path(__file__).resolve().parent / "interns.db"
SCHEMA_PATH = Path(__file__).resolve().parent / "schema.sql"

COLUMNS = [
    "application_id",
    "name",
    "email",
    "phone",
    "gender",
    "nationality",
    "city",
    "state",
    "address",
    "linkedin",
    "portfolio",
    "role",
    "work_type",
    "university",
    "major",
    "gpa",
    "graduation_year",
    "experience_count",
    "experience_text",
    "has_internship",
    "skills",
    "technical_skills",
    "soft_skills",
    "languages_text",
    "education_json",
    "experiences_json",
    "languages_json",
    "has_resume",
    "has_cover_letter",
    "resume_filename",
    "cover_letter_filename",
    "availability_date",
    "applied_at",
    "is_duplicate_applicant",
    "score",
]


def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    with get_connection() as conn:
        conn.executescript(SCHEMA_PATH.read_text(encoding="utf-8"))


def count_applications() -> int:
    init_db()
    with get_connection() as conn:
        row = conn.execute("SELECT COUNT(*) FROM applications").fetchone()
        return int(row[0]) if row else 0


def load_all_applications() -> pd.DataFrame:
    init_db()
    with get_connection() as conn:
        df = pd.read_sql_query("SELECT * FROM applications", conn)
    return df


def _serialize_value(value):
    if value is None:
        return None
    if isinstance(value, float) and pd.isna(value):
        return None
    if isinstance(value, pd.Timestamp):
        return value.isoformat() if pd.notna(value) else None
    if hasattr(value, "item"):
        try:
            return value.item()
        except (ValueError, AttributeError):
            pass
    return value


def upsert_applications(df: pd.DataFrame, filename: str = "import") -> UploadResult:
    init_db()
    result = UploadResult()
    if df.empty:
        return result

    records = df[COLUMNS].to_dict(orient="records")
    placeholders = ", ".join(["?"] * len(COLUMNS))
    col_list = ", ".join(COLUMNS)
    update_clause = ", ".join(f"{c}=excluded.{c}" for c in COLUMNS if c != "application_id")

    sql = f"""
        INSERT INTO applications ({col_list})
        VALUES ({placeholders})
        ON CONFLICT(application_id) DO UPDATE SET {update_clause}
    """

    with get_connection() as conn:
        for record in records:
            try:
                existing = conn.execute(
                    "SELECT application_id FROM applications WHERE application_id = ?",
                    (record["application_id"],),
                ).fetchone()
                conn.execute(sql, [_serialize_value(record[c]) for c in COLUMNS])
                if existing:
                    result.updated += 1
                else:
                    result.added += 1
            except Exception as exc:
                result.skipped += 1
                result.errors.append(str(exc))
        conn.execute(
            "INSERT INTO upload_history (filename, rows_added, rows_updated, rows_skipped) VALUES (?, ?, ?, ?)",
            (filename, result.added, result.updated, result.skipped),
        )
        conn.commit()

    return result


def clear_applications() -> None:
    init_db()
    with get_connection() as conn:
        conn.execute("DELETE FROM applications")
        conn.commit()


def get_upload_history() -> pd.DataFrame:
    init_db()
    with get_connection() as conn:
        return pd.read_sql_query(
            "SELECT * FROM upload_history ORDER BY uploaded_at DESC LIMIT 20",
            conn,
        )
