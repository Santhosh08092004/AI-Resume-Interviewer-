from sqlalchemy import JSON, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.mixins import created_at_column, id_column, updated_at_column


class Assessment(Base):
    __tablename__ = "assessments"

    id: Mapped[str] = id_column()
    candidate_id: Mapped[str] = mapped_column(
        ForeignKey("candidates.id", ondelete="CASCADE"), index=True, nullable=False
    )
    resume_id: Mapped[str] = mapped_column(
        ForeignKey("resumes.id", ondelete="CASCADE"), index=True, nullable=False
    )
    job_title: Mapped[str | None] = mapped_column(String(255), nullable=True)
    job_description: Mapped[str | None] = mapped_column(Text, nullable=True)
    status: Mapped[str] = mapped_column(String(32), default="in_progress")
    conversation: Mapped[list | None] = mapped_column(JSON, default=list)
    question_plan: Mapped[list | None] = mapped_column(JSON, default=list)
    created_at = created_at_column()
    updated_at = updated_at_column()

    candidate: Mapped["Candidate"] = relationship(back_populates="assessments")
    resume: Mapped["Resume"] = relationship(back_populates="assessments")
    questions: Mapped[list["Question"]] = relationship(
        back_populates="assessment", cascade="all, delete-orphan", order_by="Question.order_index"
    )
    answers: Mapped[list["Answer"]] = relationship(
        back_populates="assessment", cascade="all, delete-orphan"
    )
    evaluations: Mapped[list["Evaluation"]] = relationship(
        back_populates="assessment", cascade="all, delete-orphan"
    )
