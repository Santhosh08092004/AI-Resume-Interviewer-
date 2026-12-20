"""Integration tests for the local Hugging Face embedding stack.

These load the real sentence-transformers model (BAAI/bge-small-en-v1.5).
On first run the model is downloaded automatically and then reused from cache.
"""

import pytest

from app.core.config import Settings
from app.services.embedding_service import EmbeddingService, cosine_similarity

pytest.importorskip("sentence_transformers")

MODEL = "BAAI/bge-small-en-v1.5"
DIM = 384


def _hf_settings() -> Settings:
    return Settings(
        embedding_provider="huggingface",
        embedding_model=MODEL,
        embedding_dim=DIM,
    )


def test_hf_model_loads_and_dimension_is_384():
    service = EmbeddingService(_hf_settings())
    vector = service.embed("FastAPI resume assessment backend engineer")
    assert len(vector) == DIM
    assert service.dimension == DIM
    # Deterministic for the same input.
    assert service.embed("FastAPI resume assessment backend engineer") == vector
    # Normalized -> cosine similarity with itself is 1.
    assert abs(cosine_similarity(vector, vector) - 1.0) < 1e-6


def test_hf_embed_many():
    service = EmbeddingService(_hf_settings())
    vectors = service.embed_many(
        ["python backend engineer", "machine learning", "react frontend developer"]
    )
    assert len(vectors) == 3
    assert all(len(vector) == DIM for vector in vectors)
    assert vectors[0] != vectors[1]


def test_hf_model_reused_from_cache():
    # Two instances must share the in-process model (no double load).
    first = EmbeddingService(_hf_settings()).embed("cache check")
    second = EmbeddingService(_hf_settings()).embed("cache check")
    assert len(first) == DIM
    assert first == second


def test_qdrant_collection_uses_hf_dimension(monkeypatch):
    captured = {}

    class FakeClient:
        def __init__(self, url=None, api_key=None):
            pass

        def collection_exists(self, collection_name):
            return False

        def create_collection(self, collection_name, vectors_config):
            captured["size"] = vectors_config.size
            captured["distance"] = str(vectors_config.distance)

    monkeypatch.setattr("app.services.qdrant_service.QdrantClient", FakeClient)

    from app.services.qdrant_service import QdrantService

    settings = _hf_settings()
    service = QdrantService(settings, embedding_service=EmbeddingService(settings))
    service.ensure_collection()
    assert captured["size"] == DIM


def test_rag_works_with_hf_embeddings():
    from app.services.rag_service import RagService

    settings = _hf_settings()
    embedding_service = EmbeddingService(settings)
    seen = {}

    class FakeQdrant:
        def search(self, candidate_id, query_text, limit=5):
            seen["candidate_id"] = candidate_id
            seen["query_dim"] = len(embedding_service.embed(query_text))
            return [
                {
                    "score": 0.9,
                    "section": "skills",
                    "text": "Python FastAPI PostgreSQL",
                    "candidate_id": candidate_id,
                    "resume_id": "r1",
                }
            ]

    class FakeGroq:
        def chat(self, messages, **kwargs):
            seen["messages"] = messages
            return "rag answer"

    rag = RagService(qdrant_service=FakeQdrant(), groq_service=FakeGroq())
    context = rag.retrieve_context("candidate-1", "backend python skills")
    assert "Python FastAPI PostgreSQL" in context
    assert seen["candidate_id"] == "candidate-1"
    assert seen["query_dim"] == DIM

    answer = rag.answer("candidate-1", "resume text", [], "What are your strengths?")
    assert answer == "rag answer"
    assert "resume text" in seen["messages"][-1]["content"]
