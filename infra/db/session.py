from __future__ import annotations

from collections.abc import AsyncGenerator
from pathlib import Path

from sqlalchemy import event, text
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from app.config import Settings, get_settings
from infra.db.base import Base
from infra.db import models as _models  # noqa: F401


AsyncSessionFactory = async_sessionmaker[AsyncSession]


def _normalize_sqlite_url(db_path: str) -> str:
    path = Path(db_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    return f"sqlite+aiosqlite:///{path.as_posix()}"


def _engine_kwargs(settings: Settings) -> dict:
    kwargs: dict = {
        "echo": settings.app.debug,
        "future": True,
    }
    if not settings.database.is_sqlite:
        kwargs["pool_size"] = settings.database.pool_size
        kwargs["max_overflow"] = settings.database.max_overflow
        kwargs["pool_pre_ping"] = True
    return kwargs


def build_async_engine(
    settings: Settings | None = None,
    database_url: str | None = None,
) -> AsyncEngine:
    resolved_settings = settings or get_settings()
    url = database_url or resolved_settings.database.async_url
    if "://" not in url:
        url = _normalize_sqlite_url(url)
    elif url.startswith("sqlite:///"):
        url = url.replace("sqlite:///", "sqlite+aiosqlite:///")

    engine = create_async_engine(url, **_engine_kwargs(resolved_settings))
    if url.startswith("sqlite+aiosqlite:///"):

        @event.listens_for(engine.sync_engine, "connect")
        def _set_sqlite_pragma(dbapi_connection, connection_record):  # type: ignore[no-untyped-def]
            _ = connection_record
            cursor = dbapi_connection.cursor()
            cursor.execute("PRAGMA foreign_keys=ON")
            cursor.close()

    return engine


def build_async_session_factory(engine: AsyncEngine) -> AsyncSessionFactory:
    return async_sessionmaker(
        bind=engine,
        class_=AsyncSession,
        autoflush=False,
        expire_on_commit=False,
    )


def create_async_session_factory(database_url: str) -> AsyncSessionFactory:
    return build_async_session_factory(build_async_engine(database_url=database_url))


def get_async_session_factory() -> AsyncSessionFactory:
    return build_async_session_factory(build_async_engine())


async def get_async_session() -> AsyncGenerator[AsyncSession, None]:
    session_factory = get_async_session_factory()
    async with session_factory() as session:
        yield session


async def init_db(
    *,
    engine: AsyncEngine | None = None,
    settings: Settings | None = None,
) -> None:
    _ = _models
    owned_engine = engine is None
    current_engine = engine or build_async_engine(settings=settings)
    async with current_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    if owned_engine:
        await current_engine.dispose()


async def ping_database(session_factory: AsyncSessionFactory | None = None) -> bool:
    factory = session_factory or get_async_session_factory()
    async with factory() as session:
        result = await session.execute(text("SELECT 1"))
        return result.scalar_one() == 1
