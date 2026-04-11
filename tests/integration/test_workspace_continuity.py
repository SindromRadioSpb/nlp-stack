from __future__ import annotations

import pytest
from httpx import AsyncClient

from tests.integration.test_api_smoke import (
    _promote_package_for_publish,
    _seed_api_baseline,
)


@pytest.mark.asyncio
async def test_teacher_workspace_surfaces_cross_role_continuity_blockers(
    api_client: AsyncClient,
) -> None:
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
        f"/workspace/teacher/{seeded['teacher_id']}/packages/{package['package_id']}"
    )

    assert response.status_code == 200
    assert "Teacher → Reviewer" in response.text
    assert "State: blocked" in response.text
    assert "next create_review_bundle" in response.text
    assert "Trust baseline:" in response.text


@pytest.mark.asyncio
async def test_reviewer_workspace_surfaces_cross_role_publish_handoff(
    api_client: AsyncClient,
) -> None:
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

    review_bundle_response = await api_client.post(
        "/api/v1/review/bundles",
        headers={"X-Actor-Id": seeded["teacher_id"]},
        json={
            "artifact_type": "package",
            "artifact_id": package["package_id"],
            "queue_type": "publish_approval",
            "severity": "normal",
            "created_by": seeded["teacher_id"],
        },
    )
    bundle = review_bundle_response.json()
    await api_client.post(
        f"/api/v1/review/bundles/{bundle['review_bundle_id']}/assign",
        headers={"X-Actor-Id": seeded["teacher_id"]},
        json={"reviewer_id": "reviewer-api"},
    )

    response = await api_client.get(
        f"/workspace/reviewer/reviewer-api/bundles/{bundle['review_bundle_id']}"
    )

    assert response.status_code == 200
    assert "Reviewer → Publish" in response.text
    assert "next clear_governance_blockers" in response.text
    assert (
        "Package cannot move to assignment publish until governance blockers clear."
        in response.text
    )
