from __future__ import annotations

import pytest
from httpx import AsyncClient

from tests.integration.test_api_smoke import (
    _promote_package_for_publish,
    _seed_api_baseline,
)


@pytest.mark.asyncio
async def test_search_results_use_role_safe_deep_links(api_client: AsyncClient) -> None:
    seeded = await _seed_api_baseline()
    package_response = await api_client.post(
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
    package = package_response.json()
    await _promote_package_for_publish(package["package_id"], seeded["teacher_id"])

    teacher_search = await api_client.get(
        "/api/v1/search/",
        headers={"X-Actor-Id": seeded["teacher_id"]},
        params={"q": package["package_id"]},
    )
    assert teacher_search.status_code == 200
    teacher_result = next(
        item
        for item in teacher_search.json()["results"]
        if item["object_id"] == package["package_id"]
    )
    assert teacher_result["deep_link"].endswith(
        f"/workspace/teacher/{seeded['teacher_id']}/packages/{package['package_id']}"
    )

    learner_search = await api_client.get(
        "/api/v1/search/",
        headers={"X-Actor-Id": seeded["learner_id"]},
        params={"q": package["package_id"]},
    )
    assert learner_search.status_code == 200
    learner_result = next(
        item
        for item in learner_search.json()["results"]
        if item["object_id"] == package["package_id"]
    )
    assert learner_result["deep_link"].endswith(
        f"/workspace/student/{seeded['learner_id']}/readings/{package['package_id']}"
    )
