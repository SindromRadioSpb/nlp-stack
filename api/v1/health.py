from __future__ import annotations

from datetime import datetime, timezone

from fastapi import APIRouter
from pydantic import BaseModel
from sqlalchemy import text

from app.config import get_settings
from app.container import get_container


router = APIRouter()


class HealthResponse(BaseModel):
    status: str
    timestamp: datetime
    version: str
    database: str


@router.get("/", response_model=HealthResponse)
async def health_check() -> HealthResponse:
    settings = get_settings()
    session_factory = get_container().session_factory()
    database = "disconnected"
    async with session_factory() as session:
        result = await session.execute(text("SELECT 1"))
        if result.scalar_one() == 1:
            database = "connected"
    return HealthResponse(
        status="ok",
        timestamp=datetime.now(timezone.utc),
        version=settings.app.version,
        database=database,
    )


@router.get("/ready")
async def readiness_check() -> dict[str, str]:
    session_factory = get_container().session_factory()
    async with session_factory() as session:
        await session.execute(text("SELECT 1"))
    return {"status": "ready"}
