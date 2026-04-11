from __future__ import annotations

import pytest
from httpx import AsyncClient

from tests.integration.test_api_smoke import (
    _promote_package_for_publish,
    _seed_api_baseline,
)


@pytest.mark.asyncio
async def test_teacher_workspace_renders_provenance_and_confidence_panels(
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
    assert "Operational confidence" in response.text
    assert "Provenance and version context" in response.text
    assert "Current package source" in response.text
    assert "Review gate" in response.text
    assert "Low-trust reason:" in response.text
    assert "source_document:" in response.text


@pytest.mark.asyncio
async def test_reviewer_workspace_renders_provenance_and_confidence_panels(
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
    await api_client.post(
        f"/api/v1/review/bundles/{bundle['review_bundle_id']}/decision",
        headers={"X-Actor-Id": "reviewer-api"},
        json={
            "reviewer_id": "reviewer-api",
            "decision": "approved",
            "comment": "confidence",
        },
    )

    response = await api_client.get(
        f"/workspace/reviewer/reviewer-api/bundles/{bundle['review_bundle_id']}"
    )
    assert response.status_code == 200
    assert "Operational confidence" in response.text
    assert "Provenance and audit" in response.text
    assert "Audit completeness" in response.text
    assert "Review lineage" in response.text
    assert "audit_events:" in response.text
