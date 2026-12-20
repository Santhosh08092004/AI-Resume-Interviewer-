from app.core.errors import ValidationFailedError

try:
    import fitz  # PyMuPDF
except ImportError as exc:  # pragma: no cover
    raise ImportError("PyMuPDF is required (pip install PyMuPDF)") from exc


class PdfService:
    """Extract plain text from PDF bytes using PyMuPDF."""

    def extract_text(self, content: bytes) -> str:
        try:
            document = fitz.open(stream=content, filetype="pdf")
        except Exception as exc:
            raise ValidationFailedError(f"Invalid PDF file: {exc}") from exc
        try:
            pages = [page.get_text("text") for page in document]
        finally:
            document.close()
        text = "\n\n".join(page for page in pages if page).strip()
        if not text:
            raise ValidationFailedError("PDF contains no extractable text")
        return text
