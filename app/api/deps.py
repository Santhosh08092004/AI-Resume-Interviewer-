from fastapi import Depends

from app.agents.evaluator_agent import EvaluatorAgent
from app.agents.interviewer_agent import InterviewerAgent
from app.agents.ranking_agent import RankingAgent
from app.agents.resume_agent import ResumeAgent
from app.db.session import get_db
from app.services.embedding_service import EmbeddingService
from app.services.evaluation_service import EvaluationService
from app.services.extraction_service import ExtractionService
from app.services.groq_service import GroqService
from app.services.pdf_service import PdfService
from app.services.qdrant_service import QdrantService
from app.services.rag_service import RagService
from app.services.storage_service import StorageService


def get_groq_service() -> GroqService:
    return GroqService()


def get_embedding_service() -> EmbeddingService:
    return EmbeddingService()


def get_qdrant_service() -> QdrantService:
    return QdrantService()


def get_pdf_service() -> PdfService:
    return PdfService()


def get_storage_service() -> StorageService:
    return StorageService()


def get_extraction_service() -> ExtractionService:
    return ExtractionService(groq_service=get_groq_service(), pdf_service=get_pdf_service())


def get_rag_service() -> RagService:
    return RagService(
        qdrant_service=get_qdrant_service(),
        groq_service=get_groq_service(),
    )


def get_evaluation_service() -> EvaluationService:
    return EvaluationService()


def get_evaluator_agent() -> EvaluatorAgent:
    return EvaluatorAgent(
        groq_service=get_groq_service(),
        evaluation_service=get_evaluation_service(),
        rag_service=get_rag_service(),
    )


def get_interviewer_agent() -> InterviewerAgent:
    return InterviewerAgent(
        groq_service=get_groq_service(),
        evaluator_agent=get_evaluator_agent(),
        rag_service=get_rag_service(),
    )


def get_resume_agent() -> ResumeAgent:
    return ResumeAgent(
        storage_service=get_storage_service(),
        extraction_service=get_extraction_service(),
        qdrant_service=get_qdrant_service(),
    )


def get_ranking_agent() -> RankingAgent:
    return RankingAgent(
        groq_service=get_groq_service(),
        qdrant_service=get_qdrant_service(),
        embedding_service=get_embedding_service(),
    )
