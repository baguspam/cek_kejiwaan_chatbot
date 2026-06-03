import uuid
from datetime import datetime
from sqlalchemy import String, Integer, DateTime, ForeignKey, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, UUIDMixin, TimestampMixin


class ConsultationSession(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "consultation_sessions"

    patient_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("patients.id", ondelete="CASCADE"), nullable=False, index=True
    )
    session_date: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    input_method: Mapped[str] = mapped_column(String(30), default="voice", nullable=False)
    status: Mapped[str] = mapped_column(String(30), default="draft", nullable=False)
    started_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    ended_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    duration_seconds: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    patient = relationship("Patient", back_populates="sessions")
    transcript = relationship("Transcript", back_populates="session", uselist=False, cascade="all, delete-orphan")
    emotion_results = relationship("EmotionResult", back_populates="session", cascade="all, delete-orphan")
    llm_result = relationship("LlmResult", back_populates="session", uselist=False, cascade="all, delete-orphan")
