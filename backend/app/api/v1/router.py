from fastapi import APIRouter
from app.api.v1.endpoints import health, emotions, patients, auth

api_router = APIRouter()
api_router.include_router(health.router)
api_router.include_router(auth.router)
api_router.include_router(emotions.router)
api_router.include_router(patients.router)
