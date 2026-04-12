from __future__ import annotations

from pathlib import Path

import pytest
import pytest_asyncio
from sqlalchemy import event
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from infra.db.unit_of_work import SQLAlchemyUnitOfWork
from infra.db.base import Base
from infra.db import models as _models  # noqa: F401
from tests.integration.test_uow_repositories_async import _seed_core


@pytest_asyncio.fixture()
async def session_factory(tmp_path: Path):
    db_path = tmp_path / "test-search.sqlite3"
    url = f"sqlite+aiosqlite:///{db_path.as_posix()}"
    engine = create_async_engine(url, future=True, echo=False)

    @event.listens_for(engine.sync_engine, "connect")
    def _set_sqlite_pragma(dbapi_connection, connection_record):  # type: ignore[no-untyped-def]
        _ = connection_record
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    factory = async_sessionmaker(
        bind=engine, class_=AsyncSession, autoflush=False, expire_on_commit=False
    )
    try:
        yield factory
    finally:
        await engine.dispose()


@pytest.mark.asyncio
async def test_retrieval_trace_repository_persists_queryable_trace(
    session_factory,
) -> None:
    async with SQLAlchemyUnitOfWork(session_factory) as uow:
        ids = await _seed_core(uow)

    async with SQLAlchemyUnitOfWork(session_factory) as uow:
        await uow.search_traces.create(
            retrieval_trace_id="rt-search-test",
            query_text="shalom",
            scope_json={
                "actor_id": ids["learner_id"],
                "filters": {"object_types": ["content_package"]},
                "chosen_target": {
                    "object_type": "content_package",
                    "object_id": ids["pkg_id"],
                },
            },
            result_refs_json=[
                {"object_type": "content_package", "object_id": ids["pkg_id"]}
            ],
            rerank_model="deterministic_lexical_v1",
            created_by=ids["learner_id"],
        )
        await uow.commit()

    async with SQLAlchemyUnitOfWork(session_factory) as uow:
        traces = await uow.search_traces.get_recent_queries(ids["learner_id"], limit=10)
        assert traces[0].scope_json["chosen_target"]["object_id"] == ids["pkg_id"]
