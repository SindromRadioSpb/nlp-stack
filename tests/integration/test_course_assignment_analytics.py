from __future__ import annotations

import pytest
from httpx import AsyncClient

from tests.integration.test_api_smoke import (
    _promote_package_for_publish,
    _seed_api_baseline,
)


@pytest.mark.asyncio
async def test_course_operational_context_tracks_assignment_reach_and_uptake(
    api_client: AsyncClient,
) -> None:
    seeded = await _seed_api_baseline()
    add_member_response = await api_client.post(
        f"/api/v1/cohorts/{seeded['cohort_id']}/members",
        headers={"X-Actor-Id": seeded["teacher_id"]},
        json={"learner_id": seeded["learner_id"]},
    )
    assert add_member_response.status_code == 200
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

    review_approve = await api_client.post(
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
    bundle_id = review_approve.json()["review_bundle_id"]
    await api_client.post(
        f"/api/v1/review/bundles/{bundle_id}/assign",
        headers={"X-Actor-Id": seeded["teacher_id"]},
        json={"reviewer_id": "reviewer-api"},
    )
    await api_client.post(
        f"/api/v1/review/bundles/{bundle_id}/decision",
        headers={"X-Actor-Id": "reviewer-api"},
        json={
            "reviewer_id": "reviewer-api",
            "decision": "approved",
            "comment": "ready",
        },
    )

    assignment_response = await api_client.post(
        "/api/v1/assignments/",
        headers={"X-Actor-Id": seeded["teacher_id"]},
        json={
            "package_id": package["package_id"],
            "package_version_id": version_id,
            "cohort_id": seeded["cohort_id"],
            "title": "Institutional reach",
            "due_at": None,
            "grading_mode": "hybrid",
            "created_by": seeded["teacher_id"],
        },
    )
    assert assignment_response.status_code == 200

    await api_client.post(
        f"/api/v1/readings/{package['package_id']}/progress",
        headers={"X-Actor-Id": seeded["learner_id"]},
        json={
            "learner_id": seeded["learner_id"],
            "completion_percent": 50,
            "current_text_unit_id": "unit-api-1",
            "next_recommended_action": "practice",
        },
    )

    context_response = await api_client.get(
        "/api/v1/courses/course-api/operational-context",
        headers={"X-Actor-Id": seeded["teacher_id"]},
    )
    assert context_response.status_code == 200
    payload = context_response.json()
    assert payload["assignment_count"] >= 1
    assert payload["published_assignment_count"] >= 1
    assert payload["active_learner_count"] >= 1
