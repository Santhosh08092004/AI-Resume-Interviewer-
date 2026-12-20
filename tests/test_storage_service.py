import pytest

from app.core.config import Settings
from app.core.errors import ValidationFailedError
from app.services.storage_service import StorageService


@pytest.fixture()
def storage(tmp_path):
    settings = Settings(
        resume_storage_path=str(tmp_path / "storage" / "resumes"),
        max_resume_size_mb=1,
    )
    return StorageService(settings)


def test_save_pdf(storage):
    result = storage.save("alice resume.pdf", b"%PDF-1.4 fake content")
    assert result.file_size == len(b"%PDF-1.4 fake content")
    assert result.storage_path.endswith(".pdf")
    assert "alice" not in result.stored_filename


def test_reject_unsupported_extension(storage):
    with pytest.raises(ValidationFailedError):
        storage.save("resume.txt", b"not a pdf")


def test_reject_empty_file(storage):
    with pytest.raises(ValidationFailedError):
        storage.save("resume.pdf", b"")


def test_reject_oversized_file(storage):
    with pytest.raises(ValidationFailedError):
        storage.save("resume.pdf", b"x" * (1024 * 1024 + 1))


def test_prevents_path_traversal(storage):
    result = storage.save("..\\..\\evil.pdf", b"pdf-data")
    assert ".." not in result.storage_path
    assert result.storage_path.startswith(str(storage.root))
