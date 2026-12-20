from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class EvaluationOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    assessment_id: str
    question_id: str | None = None
    answer_id: str | None = None
    metric: str
    score: float
    feedback: str | None = None
    explanation: str | None = None
    created_at: datetime


class MetricScore(BaseModel):
    metric: str
    score: float
    feedback: str | None = None


class AssessmentResult(BaseModel):
    assessment_id: str
    candidate_id: str
    resume_id: str
    status: str
    final_score: float = Field(ge=1, le=10)
    summary: str
    metrics: dict[str, float]
    feedback: str | None = None
    explanation: str | None = None
    evaluations: list[EvaluationOut]
    question_count: int
    answered_count: int
