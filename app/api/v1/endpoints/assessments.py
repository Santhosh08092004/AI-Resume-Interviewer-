from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.agents.interviewer_agent import InterviewerAgent
from app.api.deps import get_evaluation_service, get_interviewer_agent
from app.core.errors import NotFoundError
from app.db.session import get_db
from app.models.evaluation import Evaluation
from app.schemas.assessment import (
    AnswerCreate,
    AnswerOut,
    AnswerSubmissionOut,
    AssessmentCreated,
    AssessmentOut,
    NextQuestionOut,
    QuestionOut,
    AssessmentCreate,
)
from app.schemas.evaluation import AssessmentResult, EvaluationOut
from app.services.evaluation_service import EvaluationService
from app.services.persistence import get_assessment

router = APIRouter(tags=["assessments"])


def _assessment_out(assessment) -> AssessmentOut:
    return AssessmentOut(
        id=assessment.id,
        candidate_id=assessment.candidate_id,
        resume_id=assessment.resume_id,
        job_title=assessment.job_title,
        job_description=assessment.job_description,
        status=assessment.status,
        question_count=len(assessment.questions),
        answer_count=len(assessment.answers),
        created_at=assessment.created_at,
        updated_at=assessment.updated_at,
    )


@router.post("/assessments", response_model=AssessmentCreated, status_code=201)
def create_assessment(
    payload: AssessmentCreate,
    db: Session = Depends(get_db),
    interviewer: InterviewerAgent = Depends(get_interviewer_agent),
) -> AssessmentCreated:
    assessment, question = interviewer.create_assessment(db, payload)
    return AssessmentCreated(
        assessment=_assessment_out(assessment),
        first_question=QuestionOut.model_validate(question),
    )


@router.get("/assessments/{assessment_id}", response_model=AssessmentOut)
def read_assessment(assessment_id: str, db: Session = Depends(get_db)) -> AssessmentOut:
    assessment = get_assessment(db, assessment_id)
    if assessment is None:
        raise NotFoundError("Assessment not found")
    return _assessment_out(assessment)


@router.post("/assessments/{assessment_id}/next-question", response_model=NextQuestionOut)
def next_question(
    assessment_id: str,
    db: Session = Depends(get_db),
    interviewer: InterviewerAgent = Depends(get_interviewer_agent),
) -> NextQuestionOut:
    assessment = get_assessment(db, assessment_id)
    if assessment is None:
        raise NotFoundError("Assessment not found")
    question, has_more = interviewer.next_question(db, assessment)
    db.refresh(assessment)
    return NextQuestionOut(
        question=QuestionOut.model_validate(question) if question else None,
        status=assessment.status,
        has_more=has_more,
    )


@router.post("/assessments/{assessment_id}/answers", response_model=AnswerSubmissionOut)
def submit_answer(
    assessment_id: str,
    payload: AnswerCreate,
    db: Session = Depends(get_db),
    interviewer: InterviewerAgent = Depends(get_interviewer_agent),
) -> AnswerSubmissionOut:
    assessment = get_assessment(db, assessment_id)
    if assessment is None:
        raise NotFoundError("Assessment not found")
    answer, evaluations = interviewer.record_answer(
        db, assessment, payload.question_id, payload.text
    )
    return AnswerSubmissionOut(
        answer=AnswerOut.model_validate(answer),
        evaluations=[EvaluationOut.model_validate(e) for e in evaluations],
    )


@router.get(
    "/assessments/{assessment_id}/evaluations",
    response_model=list[EvaluationOut],
)
def list_evaluations(assessment_id: str, db: Session = Depends(get_db)) -> list[EvaluationOut]:
    assessment = get_assessment(db, assessment_id)
    if assessment is None:
        raise NotFoundError("Assessment not found")
    rows = db.scalars(
        select(Evaluation)
        .where(Evaluation.assessment_id == assessment_id)
        .order_by(Evaluation.created_at)
    )
    return [EvaluationOut.model_validate(row) for row in rows]


@router.get("/assessments/{assessment_id}/result", response_model=AssessmentResult)
def get_result(
    assessment_id: str,
    db: Session = Depends(get_db),
    evaluation_service: EvaluationService = Depends(get_evaluation_service),
) -> AssessmentResult:
    assessment = get_assessment(db, assessment_id)
    if assessment is None:
        raise NotFoundError("Assessment not found")
    return evaluation_service.build_result(db, assessment)
