from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field


class CandidateInfo(BaseModel):
    name: str | None = None
    email: str | None = None
    phone: str | None = None
    location: str | None = None
    headline: str | None = None
    summary: str | None = None
    linkedin: str | None = None
    github: str | None = None


class Education(BaseModel):
    institution: str | None = None
    degree: str | None = None
    field: str | None = None
    start_date: str | None = None
    end_date: str | None = None
    gpa: str | None = None


class Experience(BaseModel):
    company: str | None = None
    title: str | None = None
    start_date: str | None = None
    end_date: str | None = None
    description: str | None = None
    bullets: list[str] = Field(default_factory=list)
    technologies: list[str] = Field(default_factory=list)


class Project(BaseModel):
    name: str | None = None
    description: str | None = None
    technologies: list[str] = Field(default_factory=list)
    url: str | None = None


class Skill(BaseModel):
    name: str | None = None
    level: str | None = None
    category: str | None = None


class Certification(BaseModel):
    name: str | None = None
    issuer: str | None = None
    year: str | None = None


class Achievement(BaseModel):
    title: str | None = None
    description: str | None = None
    year: str | None = None


class ParsedResume(BaseModel):
    """Validated structured resume output. Missing data must be null/empty, never invented."""

    model_config = ConfigDict(extra="forbid")

    candidate_info: CandidateInfo = Field(default_factory=CandidateInfo)
    education: list[Education] = Field(default_factory=list)
    experience: list[Experience] = Field(default_factory=list)
    skills: list[Skill] = Field(default_factory=list)
    projects: list[Project] = Field(default_factory=list)
    certifications: list[Certification] = Field(default_factory=list)
    achievements: list[Achievement] = Field(default_factory=list)


class MissingData(BaseModel):
    missing_fields: list[str] = Field(default_factory=list)


class ResumeOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    candidate_id: str
    original_filename: str
    stored_filename: str
    storage_path: str
    file_size: int
    content_type: str | None = None
    embedding_status: str
    missing_fields: list[str] | None = None
    created_at: datetime

