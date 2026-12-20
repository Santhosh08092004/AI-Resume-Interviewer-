from app.models.resume import Resume
from app.schemas.common import UploadResponse
from app.schemas.resume import ParsedResume
from app.services.extraction_service import ExtractionService
from app.services.persistence import get_or_create_candidate
from app.services.pdf_service import PdfService
from app.services.profile_builder import build_profile_chunks
from app.services.qdrant_service import QdrantService
from app.services.storage_service import StorageService


class ResumeAgent:
    """Orchestrates the resume upload pipeline."""

    def __init__(
        self,
        storage_service: StorageService,
        extraction_service: ExtractionService,
        qdrant_service: QdrantService,
    ) -> None:
        self.storage = storage_service
        self.extraction = extraction_service
        self.qdrant = qdrant_service

    def process_upload(
        self, session, original_filename: str, content: bytes
    ) -> UploadResponse:
        stored = self.storage.save(original_filename, content)
        raw_text = self.extraction.extract_pdf_text(content)
        parsed: ParsedResume = self.extraction.extract(raw_text)
        missing = self.extraction.detect_missing_fields(parsed)

        candidate = get_or_create_candidate(session, parsed.model_dump())

        resume = Resume(
            candidate_id=candidate.id,
            original_filename=original_filename,
            stored_filename=stored.stored_filename,
            storage_path=stored.storage_path,
            file_size=stored.file_size,
            content_type="application/pdf",
            raw_text=raw_text,
            parsed_data=parsed.model_dump(),
            missing_fields=missing,
            embedding_status="pending",
        )
        session.add(resume)
        session.flush()

        try:
            chunks = build_profile_chunks(parsed, candidate.name)
            self.qdrant.index_candidate(candidate.id, resume.id, chunks)
            resume.embedding_status = "indexed"
        except Exception:
            resume.embedding_status = "failed"

        session.commit()
        session.refresh(resume)

        return UploadResponse(
            resume_id=resume.id,
            candidate_id=candidate.id,
            stored_filename=stored.stored_filename,
            storage_path=stored.storage_path,
            file_size=stored.file_size,
            parsed_data=parsed,
            missing_fields=missing,
            embedding_status=resume.embedding_status,
        )
