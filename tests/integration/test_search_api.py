from __future__ import annotations

import pytest
from httpx import AsyncClient

from tests.integration.test_api_smoke import (
    _promote_package_for_publish,
    _seed_api_baseline,
)


@pytest.mark.asyncio
async def test_search_api_returns_trace_and_results(api_client: AsyncClient) -> None:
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

    response = await api_client.get(
        "/api/v1/search/",
        headers={"X-Actor-Id": seeded["teacher_id"]},
        params={"q": package["package_id"]},
    )
    assert response.status_code == 200
    payload = response.json()
    assert payload["trace_id"].startswith("rt-")
    assert any(
        item["object_id"] == package["package_id"] for item in payload["results"]
    )
