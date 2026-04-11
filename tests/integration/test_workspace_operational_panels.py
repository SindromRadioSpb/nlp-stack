from __future__ import annotations

import pytest
from httpx import AsyncClient

from tests.integration.test_api_smoke import (
    _promote_package_for_publish,
    _seed_api_baseline,
)


@pytest.mark.asyncio
async def test_teacher_workspace_shows_enriched_operational_panel(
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
    assert "Operational side panel" in response.text
    assert "Publish readiness" in response.text
    assert "Assignment reach" in response.text
    assert "Learner uptake" in response.text
    assert "Teacher → Reviewer" in response.text
    assert "next create_review_bundle" in response.text
    assert "Trace trace-" in response.text


@pytest.mark.asyncio
async def test_student_workspace_shows_enriched_operational_panel(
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
    version_id = await _promote_package_for_publish(
        package["package_id"], seeded["teacher_id"]
    )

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
            "comment": "panel check",
        },
    )
    await api_client.post(
        "/api/v1/assignments/",
        headers={"X-Actor-Id": seeded["teacher_id"]},
        json={
            "package_id": package["package_id"],
            "package_version_id": version_id,
            "cohort_id": seeded["cohort_id"],
            "title": "Operational panel assignment",
            "due_at": None,
            "grading_mode": "hybrid",
            "created_by": seeded["teacher_id"],
        },
    )

    response = await api_client.get(
        f"/workspace/student/{seeded['learner_id']}/readings/{package['package_id']}"
    )
    assert response.status_code == 200
    assert "Operational side panel" in response.text
    assert "Trust context" in response.text
    assert "Assignment reach" in response.text
    assert "Freshness" in response.text
    assert "Teacher → Student" in response.text
    assert "State: visible" in response.text
