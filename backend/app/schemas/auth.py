from datetime import date, datetime
from uuid import UUID
from pydantic import BaseModel, Field


class RegisterRequest(BaseModel):
    email: str = Field(min_length=5, max_length=150)
    name: str = Field(min_length=2, max_length=150)
    ktp: str = Field(min_length=3, max_length=32)
    birth_date: date
    gender: str = Field(min_length=1, max_length=30)
    password: str = Field(min_length=6, max_length=100)


class LoginRequest(BaseModel):
    email: str = Field(min_length=5, max_length=150)
    password: str = Field(min_length=6, max_length=100)


class AuthPatientOut(BaseModel):
    id: UUID
    email: str | None = None
    ktp: str
    name: str
    age: int | None = None
    birth_date: date | None = None
    gender: str | None = None
    created_at: datetime | None = None

    model_config = {"from_attributes": True}


class AuthResponse(BaseModel):
    token: str
    patient: AuthPatientOut
