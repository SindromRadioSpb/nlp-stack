from __future__ import annotations

import pytest

from app.container import get_container
from tests.integration.test_api_smoke import (
    _promote_package_for_publish,
    _seed_api_baseline,
)


@pytest.mark.asyncio
async def test_search_service_returns_deterministic_results(api_client) -> None:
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

    service = get_container().search_service()
    result = await service.search(
        actor_id=seeded["teacher_id"], query=package["package_id"]
    )
    assert result.results
    assert result.results[0].object_id == package["package_id"]
    assert result.results[0].deep_link.endswith(f"/packages/{package['package_id']}")
