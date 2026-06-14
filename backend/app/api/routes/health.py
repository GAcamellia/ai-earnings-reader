from fastapi import APIRouter
from sqlalchemy import text

from app.core.config import get_settings
from app.db import engine
from app.schemas import HealthResponse, ReadyResponse


router = APIRouter()


@router.get("/health", response_model=HealthResponse)
def healthcheck() -> HealthResponse:
    settings = get_settings()
    return HealthResponse(status="ok", app_name=settings.app_name)


@router.get("/ready", response_model=ReadyResponse)
def readiness() -> ReadyResponse:
    settings = get_settings()
    with engine.connect() as connection:
        connection.execute(text("SELECT 1"))
    return ReadyResponse(status="ok", app_name=settings.app_name, database="ok")
