import pytest

from app.schemas.resume import ParsedResume
from app.services.extraction_service import ExtractionService
from tests.fakes import fake_chat_json


class _FakeGroq:
    def chat_json(self, messages, **kwargs):
        return fake_chat_json(self, messages, **kwargs)


def test_extract_returns_validated_resume(monkeypatch):
    service = ExtractionService(groq_service=_FakeGroq())
    parsed = service.extract("Alice Johnson ... resume text")
    assert parsed.candidate_info.name == "Alice Johnson"
    assert parsed.candidate_info.email == "alice.johnson@example.com"
    assert len(parsed.skills) == 4
    assert len(parsed.experience) == 1


def test_detect_missing_fields_full_resume():
    service = ExtractionService(groq_service=_FakeGroq())
    parsed = ParsedResume(
        candidate_info={
            "name": "A",
            "email": "a@b.c",
            "phone": "123",
            "location": "X",
            "summary": "s",
        },
        experience=[{"company": "C"}],
        skills=[{"name": "Python"}],
    )
    missing = service.detect_missing_fields(parsed)
    assert "candidate_info.email" not in missing
    assert "education" in missing
    assert "projects" in missing


def test_detect_missing_fields_empty_resume():
    service = ExtractionService(groq_service=_FakeGroq())
    missing = service.detect_missing_fields(ParsedResume())
    assert "candidate_info.name" in missing
    assert "skills" in missing


def test_extract_rejects_invalid_schema(monkeypatch):
    class BadGroq:
        def chat_json(self, messages, **kwargs):
            return {"unexpected": True}

    service = ExtractionService(groq_service=BadGroq())
    with pytest.raises(Exception):
        service.extract("text")
