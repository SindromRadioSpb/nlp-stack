from __future__ import annotations

from datetime import datetime, timezone

from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel
from sqlalchemy import inspect, text

from app.config import get_settings
from app.container import get_container


router = APIRouter()


class HealthResponse(BaseModel):
    status: str
    timestamp: datetime
    version: str
    database: str
    schema_state: str


async def _is_schema_ready() -> bool:
    settings = get_settings()
    container = get_container()
    required_tables = {"organization", "user_account", "content_package"}
    if settings.app.db_bootstrap_mode == "alembic":
        required_tables.add("alembic_version")
    engine = container.engine()
    async with engine.connect() as connection:
        table_names = await connection.run_sync(
            lambda sync_conn: set(inspect(sync_conn).get_table_names())
        )
    return required_tables.issubset(table_names)


@router.get("/", response_model=HealthResponse)
async def health_check() -> HealthResponse:
    settings = get_settings()
    session_factory = get_container().session_factory()
    database = "disconnected"
    async with session_factory() as session:
        result = await session.execute(text("SELECT 1"))
        if result.scalar_one() == 1:
            database = "connected"
    schema_status = "ready" if await _is_schema_ready() else "missing"
    return HealthResponse(
        status="ok",
        timestamp=datetime.now(timezone.utc),
        version=settings.app.version,
        database=database,
        schema_state=schema_status,
    )


@router.get("/ready")
async def readiness_check() -> dict[str, str]:
    session_factory = get_container().session_factory()
    async with session_factory() as session:
        await session.execute(text("SELECT 1"))
    if not await _is_schema_ready():
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Database schema is not ready. Apply migrations before marking ready.",
        )
    return {"status": "ready"}
