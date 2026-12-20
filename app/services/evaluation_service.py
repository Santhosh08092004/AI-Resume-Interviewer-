from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import Settings, get_settings
from app.models.assessment import Assessment
from app.models.evaluation import Evaluation
from app.schemas.evaluation import AssessmentResult, EvaluationOut

CORE_METRICS = ("accuracy", "relevance", "technical", "reasoning", "completeness")


class EvaluationService:
    """Deterministic scoring from stored evaluations."""

    def __init__(self, settings: Settings | None = None) -> None:
        self.settings = settings or get_settings()
        self.weights = {
            "accuracy": self.settings.score_weight_accuracy,
            "relevance": self.settings.score_weight_relevance,
            "technical": self.settings.score_weight_technical,
            "reasoning": self.settings.score_weight_reasoning,
            "completeness": self.settings.score_weight_completeness,
        }

    def metric_averages(self, session: Session, assessment_id: str) -> dict[str, float]:
        rows = session.scalars(
            select(Evaluation).where(
                Evaluation.assessment_id == assessment_id,
                Evaluation.metric.in_(CORE_METRICS),
            )
        )
        totals: dict[str, float] = {}
        counts: dict[str, int] = {}
        for evaluation in rows:
            totals[evaluation.metric] = totals.get(evaluation.metric, 0.0) + float(evaluation.score)
            counts[evaluation.metric] = counts.get(evaluation.metric, 0) + 1
        return {
            metric: totals[metric] / counts[metric]
            for metric in CORE_METRICS
            if metric in totals and counts[metric] > 0
        }

    def compute_final_score(self, session: Session, assessment_id: str) -> float | None:
        averages = self.metric_averages(session, assessment_id)
        if not averages:
            return None
        total_weight = sum(self.weights[m] for m in averages if m in self.weights)
        if total_weight <= 0:
            return None
        weighted = sum(
            averages[m] * self.weights[m] for m in averages if m in self.weights
        ) / total_weight
        return round(max(1.0, min(10.0, weighted)), 2)

    def store_overall(self, session: Session, assessment: Assessment) -> Evaluation:
        score = self.compute_final_score(session, assessment.id)
        if score is None:
            raise ValueError("No core evaluations stored yet")
        averages = self.metric_averages(session, assessment.id)
        feedback = self._summarize(averages)
        evaluation = Evaluation(
            assessment_id=assessment.id,
            question_id=None,
            answer_id=None,
            metric="overall",
            score=score,
            feedback=feedback,
            explanation="Weighted average of stored per-answer metric evaluations.",
        )
        session.add(evaluation)
        return evaluation

    def _summarize(self, averages: dict[str, float]) -> str:
        if not averages:
            return "No evaluations available yet."
        strongest = max(averages, key=averages.get)
        weakest = min(averages, key=averages.get)
        overall = sum(averages.values()) / len(averages)
        return (
            f"Strongest dimension: {strongest} ({averages[strongest]:.1f}/10). "
            f"Area to improve: {weakest} ({averages[weakest]:.1f}/10). "
            f"Overall performance: {overall:.1f}/10."
        )

    def build_result(self, session: Session, assessment: Assessment) -> AssessmentResult:
        score = self.compute_final_score(session, assessment.id)
        if score is None:
            from app.core.errors import InsufficientDataError

            raise InsufficientDataError("No answered questions have been evaluated yet.")

        evaluations = list(
            session.scalars(
                select(Evaluation)
                .where(Evaluation.assessment_id == assessment.id)
                .order_by(Evaluation.created_at)
            )
        )
        overall = next((e for e in evaluations if e.metric == "overall"), None)
        metrics = self.metric_averages(session, assessment.id)
        return AssessmentResult(
            assessment_id=assessment.id,
            candidate_id=assessment.candidate_id,
            resume_id=assessment.resume_id,
            status=assessment.status,
            final_score=score,
            summary=overall.feedback if overall else self._summarize(metrics),
            metrics=metrics,
            feedback=overall.feedback if overall else None,
            explanation=overall.explanation if overall else None,
            evaluations=[EvaluationOut.model_validate(e) for e in evaluations],
            question_count=len(assessment.questions),
            answered_count=len(assessment.answers),
        )
