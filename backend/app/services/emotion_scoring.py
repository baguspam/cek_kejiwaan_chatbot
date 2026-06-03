import re
from decimal import Decimal
from sqlalchemy.orm import Session

from app.models.emotion import Emotion

_WORD_RE = re.compile(r"\b[\w'-]+\b", flags=re.UNICODE)


def clean_text(text: str) -> str:
    return re.sub(r"\s+", " ", text.lower()).strip()


def count_words(text: str) -> int:
    return len(_WORD_RE.findall(text))


def count_keyword(text: str, keyword: str) -> int:
    keyword = keyword.lower().strip()
    if not keyword:
        return 0

    if " " in keyword:
        pattern = re.escape(keyword)
    else:
        pattern = rf"\b{re.escape(keyword)}\b"

    return len(re.findall(pattern, text, flags=re.IGNORECASE | re.UNICODE))


def get_risk_level(total_score: float) -> str:
    if total_score >= 20:
        return "high"
    if total_score >= 10:
        return "medium"
    return "low"


def analyze_emotions(db: Session, text: str, duration_seconds: int = 60) -> dict:
    clean = clean_text(text)
    total_words = count_words(clean)
    duration_minutes = max(duration_seconds, 1) / 60

    emotions = (
        db.query(Emotion)
        .filter(Emotion.is_active.is_(True))
        .order_by(Emotion.label.asc())
        .all()
    )

    rows = []
    total_score = 0

    for emotion in emotions:
        matched_keywords = []
        raw_score = 0

        for keyword in emotion.keywords:
            if not keyword.is_active:
                continue
            count = count_keyword(clean, keyword.keyword)
            if count <= 0:
                continue
            weight = keyword.weight or 1
            score = count * weight
            raw_score += score
            matched_keywords.append(
                {
                    "keyword": keyword.keyword,
                    "count": count,
                    "weight": weight,
                    "score": score,
                }
            )

        total_score += raw_score
        rows.append(
            {
                "emotion": emotion,
                "raw_score": raw_score,
                "matched_keywords": matched_keywords,
            }
        )

    results = []
    for row in rows:
        emotion = row["emotion"]
        raw_score = float(row["raw_score"])
        percentage = (raw_score / total_score * 100) if total_score else 0
        score_per_minute = raw_score / duration_minutes if duration_minutes else raw_score
        results.append(
            {
                "emotion_id": emotion.id,
                "code": emotion.code,
                "label": emotion.label,
                "color": emotion.color,
                "raw_score": round(raw_score, 2),
                "percentage": round(percentage, 2),
                "score_per_minute": round(score_per_minute, 2),
                "matched_keywords": row["matched_keywords"],
            }
        )

    results.sort(key=lambda item: item["raw_score"], reverse=True)
    dominant = next((item["label"] for item in results if item["raw_score"] > 0), None)

    return {
        "clean_text": clean,
        "total_words": total_words,
        "total_score": round(float(total_score), 2),
        "duration_seconds": duration_seconds,
        "risk_level": get_risk_level(float(total_score)),
        "dominant_emotion": dominant,
        "results": results,
    }


def to_decimal(value: float) -> Decimal:
    return Decimal(str(round(value, 2)))
