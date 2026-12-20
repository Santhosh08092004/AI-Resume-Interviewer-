from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.answer import Answer
from app.models.assessment import Assessment
from app.models.candidate import Candidate
from app.models.evaluation import Evaluation
from app.models.question import Question
from app.models.resume import Resume


def get_or_create_candidate(session: Session, parsed: dict) -> Candidate:
    info = (parsed or {}).get("candidate_info", {}) or {}
    email = info.get("email")
    candidate = None
    if email:
        candidate = session.scalar(select(Candidate).where(Candidate.email == email))
    if candidate is None:
        candidate = Candidate(
            name=info.get("name"),
            email=email,
            phone=info.get("phone"),
            location=info.get("location"),
            headline=info.get("headline"),
        )
        session.add(candidate)
        session.flush()
    else:
        candidate.name = info.get("name") or candidate.name
        candidate.phone = info.get("phone") or candidate.phone
        candidate.location = info.get("location") or candidate.location
        candidate.headline = info.get("headline") or candidate.headline
    return candidate


def get_candidate(session: Session, candidate_id: str) -> Candidate | None:
    return session.get(Candidate, candidate_id)


def get_resume(session: Session, resume_id: str) -> Resume | None:
    return session.get(Resume, resume_id)


def get_assessment(session: Session, assessment_id: str) -> Assessment | None:
    return session.get(Assessment, assessment_id)


def get_question(session: Session, question_id: str) -> Question | None:
    return session.get(Question, question_id)


def list_resumes_for_candidate(session: Session, candidate_id: str) -> list[Resume]:
    return list(
        session.scalars(
            select(Resume).where(Resume.candidate_id == candidate_id).order_by(Resume.created_at.desc())
        )
    )


def list_indexed_resumes(session: Session) -> list[Resume]:
    return list(
        session.scalars(select(Resume).where(Resume.embedding_status == "indexed"))
    )


def latest_resume_for_candidate(session: Session, candidate_id: str) -> Resume | None:
    return session.scalar(
        select(Resume)
        .where(Resume.candidate_id == candidate_id)
        .order_by(Resume.created_at.desc())
        .limit(1)
    )


def has_unanswered_question(session: Session, assessment_id: str) -> Question | None:
    answered_question_ids = set(
        session.scalars(
            select(Answer.question_id).where(Answer.assessment_id == assessment_id)
        )
    )
    for question in session.scalars(
        select(Question)
        .where(Question.assessment_id == assessment_id)
        .order_by(Question.order_index.desc())
    ):
        if question.id not in answered_question_ids:
            return question
    return None
