from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.emotion import Emotion
from app.models.patient import Patient
from app.models.consultation_session import ConsultationSession
from app.models.transcript import Transcript
from app.models.emotion_result import EmotionResult
from app.schemas.base_response import success_response
from app.schemas.emotion import EmotionAnalyzeRequest, EmotionAnalyzeOut, EmotionOut
from app.services.emotion_scoring import analyze_emotions, to_decimal

router = APIRouter(prefix="/emotions", tags=["emotions"])


@router.get("", response_model=dict)
def list_emotions(db: Session = Depends(get_db)):
    emotions = (
        db.query(Emotion)
        .filter(Emotion.is_active.is_(True))
        .order_by(Emotion.label.asc())
        .all()
    )
    return success_response(
        data=[EmotionOut.model_validate(item).model_dump(mode="json") for item in emotions],
        message="Daftar emosi berhasil diambil",
    )


@router.post("/analyze", response_model=dict)
def analyze_text(payload: EmotionAnalyzeRequest, db: Session = Depends(get_db)):
    if not payload.text or not payload.text.strip():
        raise HTTPException(status_code=422, detail="Text tidak boleh kosong")

    patient = None
    if payload.patient_id:
        patient = db.get(Patient, payload.patient_id)
        if not patient:
            raise HTTPException(status_code=404, detail="Pasien tidak ditemukan")

    analysis = analyze_emotions(db, payload.text, payload.duration_seconds)
    session_id = None

    if patient:
        session = ConsultationSession(
            patient_id=patient.id,
            input_method=payload.input_method,
            status="completed",
            duration_seconds=payload.duration_seconds,
        )
        db.add(session)
        db.flush()

        db.add(
            Transcript(
                session_id=session.id,
                raw_text=payload.text,
                clean_text=analysis["clean_text"],
                total_words=analysis["total_words"],
                language="id",
            )
        )

        for item in analysis["results"]:
            if item["raw_score"] <= 0:
                continue
            db.add(
                EmotionResult(
                    session_id=session.id,
                    emotion_id=item["emotion_id"],
                    raw_score=to_decimal(item["raw_score"]),
                    percentage=to_decimal(item["percentage"]),
                    score_per_minute=to_decimal(item["score_per_minute"]),
                    matched_keywords=item["matched_keywords"],
                )
            )

        db.commit()
        session_id = session.id

    response = EmotionAnalyzeOut(
        session_id=session_id,
        total_words=analysis["total_words"],
        total_score=analysis["total_score"],
        duration_seconds=analysis["duration_seconds"],
        risk_level=analysis["risk_level"],
        dominant_emotion=analysis["dominant_emotion"],
        results=analysis["results"],
    )
    return success_response(
        data=response.model_dump(mode="json"),
        message="Analisis emosi berhasil",
    )
