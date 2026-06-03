from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.redis import redis_client
from app.schemas.base_response import success_response

router = APIRouter()


@router.get("/health")
async def health(db: Session = Depends(get_db)):
    services = {"api": "ok", "postgres": "down", "redis": "down"}
    try:
        db.execute(text("SELECT 1"))
        services["postgres"] = "ok"
    except Exception as e:
        services["postgres"] = f"error: {type(e).__name__}"
    try:
        pong = await redis_client.ping()
        services["redis"] = "ok" if pong else "down"
    except Exception as e:
        services["redis"] = f"error: {type(e).__name__}"

    all_ok = all(v == "ok" for v in services.values())
    return success_response(
        data={"services": services},
        message="healthy" if all_ok else "degraded",
    )
