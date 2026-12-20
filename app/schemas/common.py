from datetime import datetime

from pydantic import BaseModel, ConfigDict

from app.schemas.resume import MissingData, ParsedResume


class UploadResponse(BaseModel):
    resume_id: str
    candidate_id: str
    stored_filename: str
    storage_path: str
    file_size: int
    parsed_data: ParsedResume
    missing_fields: list[str]
    embedding_status: str


class CandidateOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    name: str | None = None
    email: str | None = None
    phone: str | None = None
    location: str | None = None
    headline: str | None = None
    created_at: datetime


class HealthResponse(BaseModel):
    status: str
    app: str
    version: str
