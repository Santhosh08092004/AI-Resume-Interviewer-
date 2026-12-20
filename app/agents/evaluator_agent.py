from sqlalchemy.orm import Session

from app.models.answer import Answer
from app.models.assessment import Assessment
from app.models.evaluation import Evaluation
from app.models.question import Question
from app.prompts.evaluation import build_evaluation_messages, build_validation_messages
from app.schemas.resume import ParsedResume
from app.services.evaluation_service import CORE_METRICS, EvaluationService
from app.services.groq_service import GroqService
from app.services.profile_builder import build_profile_text
from app.services.rag_service import RagService

VALIDATION_TYPES = {
    "skill_validation",
    "project_validation",
    "technical",
    "programming",
}


def _clamp_score(value) -> float:
    try:
        numeric = float(value)
    except (TypeError, ValueError):
        numeric = 5.0
    return max(1.0, min(10.0, round(numeric, 2)))


class EvaluatorAgent:
    """Scores answers on five metrics and validates claims against the resume."""

    def __init__(
        self,
        groq_service: GroqService,
        evaluation_service: EvaluationService | None = None,
        rag_service: RagService | None = None,
    ) -> None:
        self.groq = groq_service
        self.evaluations = evaluation_service or EvaluationService()
        self.rag = rag_service

    def _profile_text(self, assessment: Assessment) -> str:
        parsed = ParsedResume.model_validate(assessment.resume.parsed_data)
        return build_profile_text(parsed, assessment.candidate.name)

    def evaluate_answer(
        self,
        session: Session,
        assessment: Assessment,
        question: Question,
        answer: Answer,
    ) -> list[Evaluation]:
        profile_text = self._profile_text(assessment)
        rag_context = None
        if self.rag is not None:
            try:
                rag_context = self.rag.retrieve_context(
                    assessment.candidate_id, question.text, limit=5
                )
            except Exception:
                rag_context = None

        data = self.groq.chat_json(
            build_evaluation_messages(
                question.text,
                answer.text,
                profile_text,
                question.question_type,
                assessment.job_description,
                rag_context,
            ),
            temperature=0.1,
        )
        metrics = data.get("metrics") or {}
        created: list[Evaluation] = []
        for metric in CORE_METRICS:
            evaluation = Evaluation(
                assessment_id=assessment.id,
                question_id=question.id,
                answer_id=answer.id,
                metric=metric,
                score=_clamp_score(metrics.get(metric)),
                feedback=data.get("feedback"),
                explanation=data.get("explanation"),
            )
            session.add(evaluation)
            created.append(evaluation)

        if question.question_type in VALIDATION_TYPES:
            self._validate_claims(session, assessment, question, answer, profile_text)

        session.flush()
        return created

    def _validate_claims(
        self,
        session: Session,
        assessment: Assessment,
        question: Question,
        answer: Answer,
        profile_text: str,
    ) -> None:
        try:
            data = self.groq.chat_json(
                build_validation_messages(question.text, answer.text, profile_text),
                temperature=0.1,
            )
        except Exception:
            return
        consistent = data.get("consistent")
        if consistent is False:
            score = 5.0
        elif consistent is True:
            score = 9.0
        else:
            score = 7.0
        session.add(
            Evaluation(
                assessment_id=assessment.id,
                question_id=question.id,
                answer_id=answer.id,
                metric="claim_validity",
                score=score,
                feedback=data.get("flag"),
                explanation=data.get("evidence"),
            )
        )

    def complete(self, session: Session, assessment: Assessment) -> Evaluation | None:
        try:
            overall = self.evaluations.store_overall(session, assessment)
        except ValueError:
            return None
        assessment.status = "completed"
        session.flush()
        return overall
