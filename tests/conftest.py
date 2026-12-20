import os
import re
import sys
import tempfile
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

_STORAGE_DIR = Path(tempfile.mkdtemp(prefix="resume_assessment_tests_"))
os.environ["DATABASE_URL"] = "sqlite:///:memory:"
os.environ["RESUME_STORAGE_PATH"] = str(_STORAGE_DIR)
# Keep the offline unit/e2e suite hermetic; the real model is exercised in
# test_embedding_hf.py where provider settings are overridden explicitly.
os.environ["EMBEDDING_PROVIDER"] = "mock"

import pytest
from fastapi.testclient import TestClient

import app.main as main_module

from tests.fakes import (
    fake_chat,
    fake_chat_json,
    fake_delete_candidate,
    fake_ensure_collection,
    fake_index_candidate,
    fake_search,
)


@pytest.fixture()
def client(monkeypatch):
    monkeypatch.setattr(
        "app.services.groq_service.GroqService.chat_json", fake_chat_json
    )
    monkeypatch.setattr("app.services.groq_service.GroqService.chat", fake_chat)
    monkeypatch.setattr(
        "app.services.qdrant_service.QdrantService.index_candidate", fake_index_candidate
    )
    monkeypatch.setattr("app.services.qdrant_service.QdrantService.search", fake_search)
    monkeypatch.setattr(
        "app.services.qdrant_service.QdrantService.ensure_collection",
        fake_ensure_collection,
    )
    monkeypatch.setattr(
        "app.services.qdrant_service.QdrantService.delete_candidate",
        fake_delete_candidate,
    )
    monkeypatch.setattr(
        "app.services.qdrant_service.QdrantService.health",
        lambda self: {"connected": True, "collections": ["candidate_profiles"]},
    )
    with TestClient(main_module.app) as test_client:
        yield test_client


@pytest.fixture()
def sample_pdf():
    """A real, text-bearing PDF generated with PyMuPDF."""
    import fitz

    document = fitz.open()
    page = document.new_page()
    page.insert_text(
        (72, 72),
        (
            "Alice Johnson\nBackend Engineer\n\n"
            "Experienced backend engineer specializing in Python and FastAPI.\n\n"
            "Skills: Python, FastAPI, PostgreSQL, Docker\n\n"
            "Experience: Backend Engineer at TechCorp (2018 - Present). "
            "Built REST APIs with Python and FastAPI.\n\n"
            "Project: Resume AI - RAG based resume assessment platform.\n\n"
            "Education: BSc Computer Science at State University (2012-2016).\n\n"
            "Certification: AWS Solutions Architect (2021)."
        ),
    )
    data = document.tobytes()
    document.close()
    return data
