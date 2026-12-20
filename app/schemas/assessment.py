from datetime import datetime
from enum import Enum

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.evaluation import EvaluationOut
from app.schemas.resume import ParsedResume


class QuestionType(str, Enum):
    RESUME = "resume"
    SKILL_VALIDATION = "skill_validation"
    PROJECT_VALIDATION = "project_validation"
    GAP_FILLING = "gap_filling"
    TECHNICAL = "technical"
    PROGRAMMING = "programming"
    FOLLOW_UP = "follow_up"


class ConversationMessage(BaseModel):
    role: str
    content: str
    question_id: str | None = None


class AssessmentCreate(BaseModel):
    candidate_id: str
    resume_id: str
    job_title: str | None = None
    job_description: str | None = None
    question_types: list[QuestionType] | None = None


class QuestionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    assessment_id: str
    question_type: str
    category: str | None = None
    text: str
    order_index: int
    context: dict | None = None


class AnswerCreate(BaseModel):
    question_id: str
    text: str = Field(min_length=1, max_length=20000)


class AnswerOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    assessment_id: str
    question_id: str
    text: str
    created_at: datetime


class AssessmentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    candidate_id: str
    resume_id: str
    job_title: str | None = None
    job_description: str | None = None
    status: str
    question_count: int = 0
    answer_count: int = 0
    created_at: datetime
    updated_at: datetime


class NextQuestionOut(BaseModel):
    question: QuestionOut | None
    status: str
    has_more: bool


class AssessmentCreated(BaseModel):
    assessment: AssessmentOut
    first_question: QuestionOut


class AnswerSubmissionOut(BaseModel):
    answer: AnswerOut
    evaluations: list[EvaluationOut]
