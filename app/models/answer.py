from sqlalchemy import ForeignKey, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.mixins import created_at_column, id_column


class Answer(Base):
    __tablename__ = "answers"

    id: Mapped[str] = id_column()
    assessment_id: Mapped[str] = mapped_column(
        ForeignKey("assessments.id", ondelete="CASCADE"), index=True, nullable=False
    )
    question_id: Mapped[str] = mapped_column(
        ForeignKey("questions.id", ondelete="CASCADE"), index=True, nullable=False
    )
    text: Mapped[str] = mapped_column(Text, nullable=False)
    created_at = created_at_column()

    assessment: Mapped["Assessment"] = relationship(back_populates="answers")
    question: Mapped["Question"] = relationship(back_populates="answers")
    evaluations: Mapped[list["Evaluation"]] = relationship(
        back_populates="answer", cascade="all, delete-orphan"
    )
