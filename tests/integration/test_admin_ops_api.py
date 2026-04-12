from __future__ import annotations

import pytest
from httpx import AsyncClient

from tests.integration.test_api_smoke import _seed_api_baseline


@pytest.mark.asyncio
async def test_admin_library_and_role_scope_context(api_client: AsyncClient) -> None:
    seeded = await _seed_api_baseline()

    library_response = await api_client.get(
        "/api/v1/admin/library-context",
        headers={"X-Actor-Id": seeded["teacher_id"]},
    )
    assert library_response.status_code == 200
    assert library_response.json()["courses"][0]["course_id"] == "course-api"
    assert (
        library_response.json()["source_documents"][0]["document_id"]
        == seeded["source_document_id"]
    )

    role_scope_response = await api_client.get(
        "/api/v1/admin/role-scope-context",
        headers={"X-Actor-Id": seeded["teacher_id"]},
    )
    assert role_scope_response.status_code == 200
    assert "course-api" in role_scope_response.json()["owned_course_ids"]
    assert "cohort-api" in role_scope_response.json()["managed_cohort_ids"]


@pytest.mark.asyncio
async def test_admin_context_missing_actor_returns_404(api_client: AsyncClient) -> None:
    await _seed_api_baseline()
    response = await api_client.get(
        "/api/v1/admin/library-context",
        headers={"X-Actor-Id": "missing-actor"},
    )
    assert response.status_code == 404
