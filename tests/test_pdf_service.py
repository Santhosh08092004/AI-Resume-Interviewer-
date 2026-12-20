import pytest

from app.core.errors import ValidationFailedError
from app.services.pdf_service import PdfService


def test_extract_text_from_real_pdf(sample_pdf):
    text = PdfService().extract_text(sample_pdf)
    assert "Alice Johnson" in text
    assert "FastAPI" in text


def test_rejects_invalid_pdf():
    with pytest.raises(ValidationFailedError):
        PdfService().extract_text(b"this is definitely not a pdf file")
