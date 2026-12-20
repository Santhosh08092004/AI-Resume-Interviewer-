from pydantic import BaseModel, Field


class RankingRequest(BaseModel):
    job_title: str | None = None
    job_description: str = Field(min_length=10)
    candidate_ids: list[str] | None = None


class RankedCandidate(BaseModel):
    candidate_id: str
    resume_id: str
    candidate_name: str | None = None
    score: float = Field(ge=0, le=10)
    similarity: float = Field(ge=0, le=1)
    matched_skills: list[str] = Field(default_factory=list)
    missing_skills: list[str] = Field(default_factory=list)
    summary: str | None = None


class RankingResponse(BaseModel):
    job_title: str | None = None
    ranking: list[RankedCandidate]
