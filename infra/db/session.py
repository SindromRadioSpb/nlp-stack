from __future__ import annotations

from pathlib import Path

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine


def _normalize_sqlite_url(db_path: str) -> str:
    path = Path(db_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    return f"sqlite+aiosqlite:///{path.as_posix()}"


def create_async_session_factory(database_url: str) -> async_sessionmaker[AsyncSession]:
    url = database_url
    if "://" not in database_url:
        url = _normalize_sqlite_url(database_url)
    elif database_url.startswith("sqlite:///"):
        url = database_url.replace("sqlite:///", "sqlite+aiosqlite:///")
    engine = create_async_engine(url, future=True, echo=False)
    return async_sessionmaker(
        bind=engine, class_=AsyncSession, autoflush=False, expire_on_commit=False
    )
