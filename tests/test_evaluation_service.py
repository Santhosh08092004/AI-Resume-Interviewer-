import pytest

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.db.base import Base
from app.models.assessment import Assessment
from app.models.candidate import Candidate
from app.models.evaluation import Evaluation
from app.models.resume import Resume
from app.services.evaluation_service import EvaluationService


@pytest.fixture()
def session():
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    factory = sessionmaker(bind=engine, autoflush=False, autocommit=False)
    db = factory()
    yield db
    db.close()


def _seed(session):
    candidate = Candidate(name="Alice", email="a@example.com")
    session.add(candidate)
    session.flush()
    resume = Resume(
        candidate_id=candidate.id,
        original_filename="r.pdf",
        stored_filename="x.pdf",
        storage_path="/tmp/x.pdf",
        file_size=10,
    )
    session.add(resume)
    session.flush()
    assessment = Assessment(
        candidate_id=candidate.id, resume_id=resume.id, status="in_progress"
    )
    session.add(assessment)
    session.flush()
    return assessment


def test_compute_final_score_weighted(session):
    assessment = _seed(session)
    scores = {
        "accuracy": 8.0,
        "relevance": 6.0,
        "technical": 8.0,
        "reasoning": 7.0,
        "completeness": 9.0,
    }
    for metric, score in scores.items():
        session.add(
            Evaluation(
                assessment_id=assessment.id,
                question_id=None,
                answer_id=None,
                metric=metric,
                score=score,
            )
        )
    session.flush()
    service = EvaluationService()
    expected = (
        8.0 * 0.2 + 6.0 * 0.25 + 8.0 * 0.25 + 7.0 * 0.15 + 9.0 * 0.15
    ) / 1.0
    result = service.compute_final_score(session, assessment.id)
    assert result == pytest.approx(round(expected, 2))


def test_compute_final_score_clamped(session):
    assessment = _seed(session)
    for metric in ("accuracy", "relevance", "technical", "reasoning", "completeness"):
        session.add(
            Evaluation(
                assessment_id=assessment.id,
                metric=metric,
                score=100.0,
            )
        )
    session.flush()
    assert EvaluationService().compute_final_score(session, assessment.id) == 10.0


def test_compute_final_score_no_evaluations(session):
    assessment = _seed(session)
    assert EvaluationService().compute_final_score(session, assessment.id) is None


def test_metric_averages(session):
    assessment = _seed(session)
    session.add(
        Evaluation(assessment_id=assessment.id, metric="accuracy", score=6.0)
    )
    session.add(
        Evaluation(assessment_id=assessment.id, metric="accuracy", score=8.0)
    )
    session.flush()
    averages = EvaluationService().metric_averages(session, assessment.id)
    assert averages["accuracy"] == 7.0
