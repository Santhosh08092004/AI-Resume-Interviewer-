from app.core.errors import UpstreamError
from app.services.groq_service import GroqService
from app.services.qdrant_service import QdrantService


class RagService:
    """Retrieval-augmented generation: Qdrant context + recent chat -> Groq."""

    def __init__(
        self,
        qdrant_service: QdrantService,
        groq_service: GroqService,
    ) -> None:
        self.qdrant = qdrant_service
        self.groq = groq_service

    def retrieve_context(self, candidate_id: str, query: str, limit: int = 5) -> str:
        try:
            hits = self.qdrant.search(candidate_id, query, limit=limit)
        except UpstreamError:
            return ""
        if not hits:
            return ""
        lines = []
        for hit in hits:
            lines.append(f"[{hit.get('section') or 'resume'}] {hit.get('text')}")
        return "\n".join(lines)

    def answer(
        self,
        candidate_id: str,
        resume_text: str,
        conversation: list[dict[str, str]],
        question_text: str,
    ) -> str:
        context = self.retrieve_context(candidate_id, question_text, limit=5)
        recent = conversation[-8:]
        transcript = "\n".join(f"{m.get('role','user').upper()}: {m.get('content')}" for m in recent)
        messages = [
            {
                "role": "system",
                "content": (
                    "You are an AI assistant helping with a resume-driven assessment pipeline.\n"
                    "Answer using ONLY the provided candidate context and resume. If the context "
                    "does not contain the answer, say you cannot determine it from the resume.\n"
                    "Do not invent facts about the candidate."
                ),
            },
            {
                "role": "user",
                "content": (
                    f"CANDIDATE RESUME:\n{resume_text[:8000]}\n\n"
                    f"RETRIEVED CONTEXT:\n{context or '(none retrieved)'}\n\n"
                    f"RECENT CONVERSATION:\n{transcript or '(none)'}\n\n"
                    f"QUESTION: {question_text}"
                ),
            },
        ]
        return self.groq.chat(messages, temperature=0.2)
