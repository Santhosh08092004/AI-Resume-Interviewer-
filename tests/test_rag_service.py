from app.services.groq_service import GroqService
from app.services.rag_service import RagService


class _FakeQdrant:
    def __init__(self, hits):
        self.hits = hits
        self.searched = []

    def search(self, candidate_id, query_text, limit=5):
        self.searched.append((candidate_id, query_text))
        return self.hits


class _FakeGroq:
    def __init__(self):
        self.last_messages = None

    def chat(self, messages, **kwargs):
        self.last_messages = messages
        return "rag answer"


def test_retrieve_context_formats_hits():
    qdrant = _FakeQdrant(
        [
            {"score": 0.9, "section": "skills", "text": "Python FastAPI"},
            {"score": 0.8, "section": "experience", "text": "Backend at TechCorp"},
        ]
    )
    rag = RagService(qdrant_service=qdrant, groq_service=_FakeGroq())
    context = rag.retrieve_context("candidate-1", "python skills")
    assert "Python FastAPI" in context
    assert "[skills]" in context
    assert qdrant.searched == [("candidate-1", "python skills")]


def test_answer_uses_groq():
    qdrant = _FakeQdrant([])
    groq = _FakeGroq()
    rag = RagService(qdrant_service=qdrant, groq_service=groq)
    result = rag.answer(
        "candidate-1", "resume text", [], "What do you know?"
    )
    assert result == "rag answer"
    assert "resume text" in groq.last_messages[-1]["content"]
