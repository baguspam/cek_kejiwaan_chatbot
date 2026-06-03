from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import or_
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import create_access_token, hash_password, verify_password
from app.models.patient import Patient
from app.schemas.auth import AuthPatientOut, LoginRequest, RegisterRequest
from app.schemas.base_response import success_response
from app.services.date_utils import calculate_age

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=dict)
def register(payload: RegisterRequest, db: Session = Depends(get_db)):
    email = payload.email.strip().lower()
    ktp = payload.ktp.strip()

    existing = (
        db.query(Patient)
        .filter(or_(Patient.email == email, Patient.ktp == ktp))
        .first()
    )
    if existing:
        if existing.email == email:
            raise HTTPException(status_code=409, detail="Email sudah terdaftar")
        raise HTTPException(status_code=409, detail="No. KTP sudah terdaftar")

    patient = Patient(
        email=email,
        ktp=ktp,
        name=payload.name.strip(),
        birth_date=payload.birth_date,
        age=calculate_age(payload.birth_date),
        gender=payload.gender,
        password_hash=hash_password(payload.password),
    )
    db.add(patient)
    db.commit()
    db.refresh(patient)

    return success_response(
        data={
            "token": create_access_token(),
            "patient": AuthPatientOut.model_validate(patient).model_dump(mode="json"),
        },
        message="Registrasi berhasil",
    )


@router.post("/login", response_model=dict)
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    email = payload.email.strip().lower()
    patient = db.query(Patient).filter(Patient.email == email).first()

    if not patient or not verify_password(payload.password, patient.password_hash):
        raise HTTPException(status_code=401, detail="Email atau password salah")

    return success_response(
        data={
            "token": create_access_token(),
            "patient": AuthPatientOut.model_validate(patient).model_dump(mode="json"),
        },
        message="Login berhasil",
    )
