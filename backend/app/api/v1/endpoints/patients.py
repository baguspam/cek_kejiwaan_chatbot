from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import or_
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import hash_password
from app.models.patient import Patient
from app.schemas.base_response import success_response
from app.schemas.patient import PatientCreate, PatientOut
from app.services.date_utils import calculate_age

router = APIRouter(prefix="/patients", tags=["patients"])


@router.get("", response_model=dict)
def list_patients(db: Session = Depends(get_db)):
    patients = db.query(Patient).order_by(Patient.created_at.desc()).limit(50).all()
    return success_response(
        data=[PatientOut.model_validate(item).model_dump(mode="json") for item in patients],
        message="Daftar pasien berhasil diambil",
    )


@router.post("", response_model=dict)
def create_patient(payload: PatientCreate, db: Session = Depends(get_db)):
    ktp = payload.ktp.strip()
    email = payload.email.strip().lower() if payload.email else None

    filters = [Patient.ktp == ktp]
    if email:
        filters.append(Patient.email == email)

    existing = db.query(Patient).filter(or_(*filters)).first()
    if existing:
        if email and existing.email == email:
            raise HTTPException(status_code=409, detail="Email pasien sudah terdaftar")
        raise HTTPException(status_code=409, detail="KTP pasien sudah terdaftar")

    data = payload.model_dump(exclude={"password"})
    data["ktp"] = ktp
    data["email"] = email
    if payload.birth_date:
        data["age"] = calculate_age(payload.birth_date)

    patient = Patient(**data)
    if payload.password:
        patient.password_hash = hash_password(payload.password)

    db.add(patient)
    db.commit()
    db.refresh(patient)
    return success_response(
        data=PatientOut.model_validate(patient).model_dump(mode="json"),
        message="Pasien berhasil dibuat",
    )
