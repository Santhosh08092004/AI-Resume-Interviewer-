from sqlalchemy import JSON, Boolean, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.mixins import created_at_column, id_column, updated_at_column


class Resume(Base):
    __tablename__ = "resumes"

    id: Mapped[str] = id_column()
    candidate_id: Mapped[str] = mapped_column(
        ForeignKey("candidates.id", ondelete="CASCADE"), index=True, nullable=False
    )
    original_filename: Mapped[str] = mapped_column(String(255), nullable=False)
    stored_filename: Mapped[str] = mapped_column(String(255), nullable=False, unique=True)
    storage_path: Mapped[str] = mapped_column(String(512), nullable=False)
    file_size: Mapped[int] = mapped_column(Integer, nullable=False)
    content_type: Mapped[str | None] = mapped_column(String(128), nullable=True)
    raw_text: Mapped[str | None] = mapped_column(Text, nullable=True)
    parsed_data: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    missing_fields: Mapped[list | None] = mapped_column(JSON, nullable=True)
    embedding_status: Mapped[str] = mapped_column(String(32), default="pending")
    created_at = created_at_column()
    updated_at = updated_at_column()

    candidate: Mapped["Candidate"] = relationship(back_populates="resumes")
    assessments: Mapped[list["Assessment"]] = relationship(
        back_populates="resume", cascade="all, delete-orphan"
    )
