from datetime import date, datetime
from uuid import UUID
from pydantic import BaseModel, Field


class PatientCreate(BaseModel):
    ktp: str = Field(min_length=3, max_length=32)
    email: str | None = Field(default=None, min_length=5, max_length=150)
    password: str | None = Field(default=None, min_length=6, max_length=100)
    name: str = Field(min_length=2, max_length=150)
    age: int | None = Field(default=None, ge=0, le=120)
    birth_date: date | None = None
    gender: str | None = None
    phone: str | None = None
    address: str | None = None


class PatientOut(BaseModel):
    id: UUID
    ktp: str
    email: str | None = None
    name: str
    age: int | None = None
    birth_date: date | None = None
    gender: str | None = None
    phone: str | None = None
    address: str | None = None
    created_at: datetime | None = None
    updated_at: datetime | None = None

    model_config = {"from_attributes": True}
