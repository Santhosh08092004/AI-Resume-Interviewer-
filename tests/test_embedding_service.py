from app.core.config import Settings
from app.services.embedding_service import EmbeddingService, cosine_similarity


def test_mock_embedding_is_deterministic():
    service = EmbeddingService(Settings(embedding_provider="mock", embedding_dim=16))
    a = service.embed("Python FastAPI PostgreSQL")
    b = service.embed("Python FastAPI PostgreSQL")
    assert a == b
    assert len(a) == 16


def test_mock_embedding_is_normalized():
    service = EmbeddingService(Settings(embedding_provider="mock", embedding_dim=16))
    vector = service.embed("some resume text here")
    norm = sum(v * v for v in vector) ** 0.5
    assert abs(norm - 1.0) < 1e-6


def test_cosine_similarity_identical_is_one():
    service = EmbeddingService(Settings(embedding_provider="mock", embedding_dim=16))
    a = service.embed("machine learning engineer")
    assert abs(cosine_similarity(a, a) - 1.0) < 1e-6


def test_cosine_similarity_different():
    service = EmbeddingService(Settings(embedding_provider="mock", embedding_dim=64))
    a = service.embed("python backend")
    b = service.embed("cooking recipes")
    assert 0.0 <= cosine_similarity(a, b) <= 1.0
