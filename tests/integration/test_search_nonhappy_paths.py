from __future__ import annotations

import pytest
from httpx import AsyncClient

from tests.integration.test_api_smoke import _seed_api_baseline


@pytest.mark.asyncio
async def test_search_handles_empty_result_and_forbidden_objects(
    api_client: AsyncClient,
) -> None:
    seeded = await _seed_api_baseline()

    no_result = await api_client.get(
        "/api/v1/search/",
        headers={"X-Actor-Id": seeded["teacher_id"]},
        params={"q": "definitely-missing-object"},
    )
    assert no_result.status_code == 200
    assert no_result.json()["results"] == []

    draft_package_response = await api_client.post(
        "/api/v1/packages/",
        headers={"X-Actor-Id": seeded["teacher_id"]},
        json={
            "lesson_id": seeded["lesson_id"],
            "source_document_id": seeded["source_document_id"],
            "package_kind": "reading",
            "target_level": "A1",
            "created_by": seeded["teacher_id"],
        },
    )
    draft_package = draft_package_response.json()

    learner_search = await api_client.get(
        "/api/v1/search/",
        headers={"X-Actor-Id": seeded["learner_id"]},
        params={"q": draft_package["package_id"]},
    )
    assert learner_search.status_code == 200
    assert all(
        item["object_id"] != draft_package["package_id"]
        for item in learner_search.json()["results"]
    )

    deleted_context = await api_client.get(
        "/api/v1/search/context/course/missing-course",
        headers={"X-Actor-Id": seeded["teacher_id"]},
    )
    assert deleted_context.status_code == 404
