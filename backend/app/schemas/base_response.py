from typing import Any, Generic, TypeVar
from pydantic import BaseModel, Field

T = TypeVar("T")


class BaseResponse(BaseModel, Generic[T]):
    success: bool = True
    message: str = "ok"
    data: T | None = None
    errors: list[str] | None = None


def success_response(data: Any = None, message: str = "ok") -> dict:
    return {"success": True, "message": message, "data": data, "errors": None}


def error_response(message: str, errors: list[str] | None = None) -> dict:
    return {"success": False, "message": message, "data": None, "errors": errors or []}
