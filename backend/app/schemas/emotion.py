from uuid import UUID
from pydantic import BaseModel


class EmotionOut(BaseModel):
    id: UUID
    code: str
    label: str
    description: str | None = None
    color: str | None = None
    is_active: bool

    model_config = {"from_attributes": True}


class EmotionAnalyzeRequest(BaseModel):
    text: str
    patient_id: UUID | None = None
    duration_seconds: int = 60
    input_method: str = "text"


class MatchedKeywordOut(BaseModel):
    keyword: str
    count: int
    weight: int
    score: int


class EmotionScoreOut(BaseModel):
    emotion_id: UUID
    code: str
    label: str
    color: str | None = None
    raw_score: float
    percentage: float
    score_per_minute: float
    matched_keywords: list[MatchedKeywordOut]


class EmotionAnalyzeOut(BaseModel):
    session_id: UUID | None = None
    total_words: int
    total_score: float
    duration_seconds: int
    risk_level: str
    dominant_emotion: str | None = None
    results: list[EmotionScoreOut]
