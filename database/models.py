"""Data models for the applications dashboard."""

from dataclasses import dataclass, field
from typing import Any


@dataclass
class Application:
    application_id: str
    name: str = ""
    email: str = ""
    phone: str = ""
    gender: str = ""
    nationality: str = ""
    city: str = ""
    state: str = ""
    address: str = ""
    linkedin: str = ""
    portfolio: str = ""
    role: str = ""
    work_type: str = ""
    university: str = ""
    major: str = ""
    gpa: float | None = None
    graduation_year: str = ""
    experience_count: int = 0
    experience_text: str = ""
    has_internship: bool = False
    skills: str = ""
    technical_skills: str = ""
    soft_skills: str = ""
    languages_text: str = ""
    education_json: str = "[]"
    experiences_json: str = "[]"
    languages_json: str = "[]"
    has_resume: bool = False
    has_cover_letter: bool = False
    resume_filename: str = ""
    cover_letter_filename: str = ""
    availability_date: str = ""
    applied_at: str = ""
    is_duplicate_applicant: bool = False
    score: float = 0.0

    def to_dict(self) -> dict[str, Any]:
        return {
            "application_id": self.application_id,
            "name": self.name,
            "email": self.email,
            "phone": self.phone,
            "gender": self.gender,
            "nationality": self.nationality,
            "city": self.city,
            "state": self.state,
            "address": self.address,
            "linkedin": self.linkedin,
            "portfolio": self.portfolio,
            "role": self.role,
            "work_type": self.work_type,
            "university": self.university,
            "major": self.major,
            "gpa": self.gpa,
            "graduation_year": self.graduation_year,
            "experience_count": self.experience_count,
            "experience_text": self.experience_text,
            "has_internship": int(self.has_internship),
            "skills": self.skills,
            "technical_skills": self.technical_skills,
            "soft_skills": self.soft_skills,
            "languages_text": self.languages_text,
            "education_json": self.education_json,
            "experiences_json": self.experiences_json,
            "languages_json": self.languages_json,
            "has_resume": int(self.has_resume),
            "has_cover_letter": int(self.has_cover_letter),
            "resume_filename": self.resume_filename,
            "cover_letter_filename": self.cover_letter_filename,
            "availability_date": self.availability_date,
            "applied_at": self.applied_at,
            "is_duplicate_applicant": int(self.is_duplicate_applicant),
            "score": self.score,
        }


@dataclass
class UploadResult:
    added: int = 0
    updated: int = 0
    skipped: int = 0
    errors: list[str] = field(default_factory=list)
