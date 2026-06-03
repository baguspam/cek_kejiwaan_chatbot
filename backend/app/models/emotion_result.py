import uuid
from datetime import datetime
from decimal import Decimal
from sqlalchemy import Numeric, ForeignKey, DateTime, func
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, UUIDMixin


class EmotionResult(Base, UUIDMixin):
    __tablename__ = "emotion_results"

    session_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("consultation_sessions.id", ondelete="CASCADE"), nullable=False, index=True
    )
    emotion_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("emotions.id", ondelete="CASCADE"), nullable=False
    )
    raw_score: Mapped[Decimal] = mapped_column(Numeric(10, 2), default=0, nullable=False)
    percentage: Mapped[Decimal] = mapped_column(Numeric(5, 2), default=0, nullable=False)
    score_per_minute: Mapped[Decimal] = mapped_column(Numeric(10, 2), default=0, nullable=False)
    matched_keywords: Mapped[list] = mapped_column(JSONB, default=list, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    session = relationship("ConsultationSession", back_populates="emotion_results")
    emotion = relationship("Emotion")
