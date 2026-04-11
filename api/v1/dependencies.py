from __future__ import annotations

from collections.abc import AsyncGenerator

from fastapi import Header, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.container import get_container


async def get_db_session() -> AsyncGenerator[AsyncSession, None]:
    session_factory = get_container().session_factory()
    async with session_factory() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise


def get_optional_actor_id(x_actor_id: str | None = Header(default=None)) -> str | None:
    return x_actor_id


def require_actor_id(x_actor_id: str | None = Header(default=None)) -> str:
    if not x_actor_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="X-Actor-Id header is required.",
        )
    return x_actor_id


def ensure_actor_match(actor_id: str, expected_actor_id: str) -> None:
    if actor_id != expected_actor_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Actor header does not match request payload.",
        )
