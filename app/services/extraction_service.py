from app.core.errors import UpstreamError
from app.prompts.extraction import build_extraction_messages
from app.schemas.resume import ParsedResume
from app.services.groq_service import GroqService
from app.services.pdf_service import PdfService


class ExtractionService:
    """Extract structured candidate data from raw resume text via PyMuPDF + Groq."""

    def __init__(
        self,
        groq_service: GroqService,
        pdf_service: PdfService | None = None,
    ) -> None:
        self.groq = groq_service
        self.pdf = pdf_service or PdfService()

    def extract_pdf_text(self, content: bytes) -> str:
        return self.pdf.extract_text(content)

    def extract(self, raw_text: str) -> ParsedResume:
        try:
            data = self.groq.chat_json(build_extraction_messages(raw_text), temperature=0.0)
        except Exception as exc:
            if isinstance(exc, UpstreamError):
                raise
            raise UpstreamError(f"Resume extraction failed: {exc}") from exc
        try:
            return ParsedResume.model_validate(data)
        except Exception as exc:
            raise UpstreamError(
                f"Resume extraction returned data that failed schema validation: {exc}"
            ) from exc

    def detect_missing_fields(self, parsed: ParsedResume) -> list[str]:
        missing: list[str] = []
        info = parsed.candidate_info
        if not info.name:
            missing.append("candidate_info.name")
        if not info.email:
            missing.append("candidate_info.email")
        if not info.phone:
            missing.append("candidate_info.phone")
        if not info.location:
            missing.append("candidate_info.location")
        if not info.summary:
            missing.append("candidate_info.summary")
        if not parsed.education:
            missing.append("education")
        if not parsed.experience:
            missing.append("experience")
        if not parsed.skills:
            missing.append("skills")
        if not parsed.projects:
            missing.append("projects")
        if not parsed.certifications:
            missing.append("certifications")
        if not parsed.achievements:
            missing.append("achievements")
        return missing
