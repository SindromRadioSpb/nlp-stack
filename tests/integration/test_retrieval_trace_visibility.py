from __future__ import annotations

import pytest
from httpx import AsyncClient

from app.container import get_container
from infra.db.unit_of_work import SQLAlchemyUnitOfWork
from tests.integration.test_api_smoke import _seed_api_baseline


@pytest.mark.asyncio
async def test_search_context_panel_and_trace_visibility(
    api_client: AsyncClient,
) -> None:
    seeded = await _seed_api_baseline()

    response = await api_client.get(
        "/api/v1/search/",
        headers={"X-Actor-Id": seeded["teacher_id"]},
        params={"q": "Course API"},
    )
    assert response.status_code == 200
    trace_id = response.json()["trace_id"]

    context = await api_client.get(
        "/api/v1/search/context/course/course-api",
        headers={"X-Actor-Id": seeded["teacher_id"]},
    )
    assert context.status_code == 200
    assert context.json()["title"] == "Course API"

    async with SQLAlchemyUnitOfWork(get_container().session_factory()) as uow:
        trace = await uow.search_traces.get_by_id(trace_id)
        assert trace is not None
        assert trace.scope_json["actor_id"] == seeded["teacher_id"]
