from sqlalchemy import select
from sqlalchemy.orm import Session

from app.agents.evaluator_agent import EvaluatorAgent
from app.core.errors import NotFoundError, UpstreamError, ValidationFailedError
from app.models.answer import Answer
from app.models.assessment import Assessment
from app.models.question import Question
from app.prompts.questions import build_followup_messages, build_resume_questions_messages
from app.schemas.assessment import AssessmentCreate
from app.schemas.resume import ParsedResume
from app.services.groq_service import GroqService
from app.services.persistence import get_question, get_resume, has_unanswered_question
from app.services.profile_builder import build_profile_text
from app.services.rag_service import RagService

DEFAULT_PLAN = [
    "resume",
    "follow_up",
    "skill_validation",
    "project_validation",
    "gap_filling",
    "technical",
    "programming",
]


class InterviewerAgent:
    """Drives the dynamic, resume-grounded interview."""

    def __init__(
        self,
        groq_service: GroqService,
        evaluator_agent: EvaluatorAgent,
        rag_service: RagService | None = None,
    ) -> None:
        self.groq = groq_service
        self.evaluator = evaluator_agent
        self.rag = rag_service

    def create_assessment(
        self, session: Session, payload: AssessmentCreate
    ) -> tuple[Assessment, Question]:
        resume = get_resume(session, payload.resume_id)
        if resume is None or resume.candidate_id != payload.candidate_id:
            raise NotFoundError("Resume not found for this candidate")
        if not resume.parsed_data:
            raise ValidationFailedError("Resume has no parsed data to base questions on")

        plan = [item.value for item in payload.question_types] if payload.question_types else DEFAULT_PLAN

        assessment = Assessment(
            candidate_id=payload.candidate_id,
            resume_id=payload.resume_id,
            job_title=payload.job_title,
            job_description=payload.job_description,
            status="in_progress",
            conversation=[],
            question_plan=plan,
        )
        session.add(assessment)
        session.flush()

        question = self._generate_question(session, assessment, plan[0], previous_answer=None)
        session.commit()
        session.refresh(assessment)
        return assessment, question

    def next_question(
        self, session: Session, assessment: Assessment
    ) -> tuple[Question | None, bool]:
        pending = has_unanswered_question(session, assessment.id)
        if pending is not None:
            raise ValidationFailedError(
                "Answer the current question before requesting the next one."
            )
        plan = assessment.question_plan or DEFAULT_PLAN
        asked = len(assessment.questions)
        if asked >= len(plan):
            self.evaluator.complete(session, assessment)
            session.commit()
            return None, False

        question_type = plan[asked]
        previous_answer = self._last_answer(session, assessment)
        question = self._generate_question(
            session, assessment, question_type, previous_answer
        )
        session.commit()
        return question, True

    def record_answer(
        self, session: Session, assessment: Assessment, question_id: str, text: str
    ) -> tuple[Answer, list]:
        question = get_question(session, question_id)
        if question is None or question.assessment_id != assessment.id:
            raise NotFoundError("Question not found for this assessment")

        answer = Answer(
            assessment_id=assessment.id,
            question_id=question.id,
            text=text,
        )
        session.add(answer)
        session.flush()

        conversation = assessment.conversation or []
        conversation.append({"role": "user", "content": text, "question_id": question.id})
        assessment.conversation = conversation

        evaluations = self.evaluator.evaluate_answer(session, assessment, question, answer)
        session.commit()
        session.refresh(answer)
        return answer, evaluations

    def _generate_question(
        self,
        session: Session,
        assessment: Assessment,
        question_type: str,
        previous_answer: Answer | None,
    ) -> Question:
        parsed = ParsedResume.model_validate(assessment.resume.parsed_data)
        profile_text = build_profile_text(parsed, assessment.candidate.name)

        rag_context = None
        if self.rag is not None:
            try:
                rag_context = self.rag.retrieve_context(
                    assessment.candidate_id,
                    f"{question_type} {assessment.job_title or ''}".strip(),
                    limit=5,
                )
            except Exception:
                rag_context = None

        if question_type == "follow_up":
            if previous_answer is None:
                raise ValidationFailedError("No previous answer available for a follow-up.")
            messages = build_followup_messages(
                profile_text, assessment.conversation or [], previous_answer.text
            )
        else:
            messages = build_resume_questions_messages(
                parsed,
                question_type,
                assessment.job_title,
                assessment.job_description,
                rag_context,
            )

        data = self.groq.chat_json(messages, temperature=0.4)
        text = (data.get("text") or "").strip()
        if not text:
            raise UpstreamError("Question generation returned an empty question")

        question = Question(
            assessment_id=assessment.id,
            question_type=question_type,
            category=question_type,
            text=text,
            context={"rag_context": rag_context} if rag_context else None,
            order_index=len(assessment.questions),
        )
        session.add(question)

        conversation = assessment.conversation or []
        conversation.append(
            {"role": "assistant", "content": text, "question_id": question.id}
        )
        assessment.conversation = conversation
        session.flush()
        return question

    def _last_answer(self, session: Session, assessment: Assessment) -> Answer | None:
        return session.scalar(
            select(Answer)
            .where(Answer.assessment_id == assessment.id)
            .order_by(Answer.created_at.desc())
            .limit(1)
        )
