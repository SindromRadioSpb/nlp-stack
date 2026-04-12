from __future__ import annotations

import pytest
from httpx import AsyncClient

from tests.integration.test_api_smoke import (
    _promote_package_for_publish,
    _seed_api_baseline,
)


@pytest.mark.asyncio
async def test_course_operational_context_and_cohort_crud(
    api_client: AsyncClient,
) -> None:
    seeded = await _seed_api_baseline()

    create_response = await api_client.post(
        "/api/v1/cohorts/",
        headers={"X-Actor-Id": seeded["teacher_id"]},
        json={
            "course_id": "course-api",
            "title": "Second Cohort",
            "status": "active",
        },
    )
    assert create_response.status_code == 200
    cohort = create_response.json()

    add_member_response = await api_client.post(
        f"/api/v1/cohorts/{cohort['cohort_id']}/members",
        headers={"X-Actor-Id": seeded["teacher_id"]},
        json={"learner_id": seeded["learner_id"]},
    )
    assert add_member_response.status_code == 200
    assert len(add_member_response.json()["members"]) == 1

    operational_response = await api_client.get(
        "/api/v1/courses/course-api/operational-context",
        headers={"X-Actor-Id": seeded["teacher_id"]},
    )
    assert operational_response.status_code == 200
    payload = operational_response.json()
    assert payload["course"]["course_id"] == "course-api"
    assert any(
        item["cohort"]["cohort_id"] == "cohort-api" for item in payload["cohorts"]
    )

    remove_member_response = await api_client.delete(
        f"/api/v1/cohorts/{cohort['cohort_id']}/members/{seeded['learner_id']}",
        headers={"X-Actor-Id": seeded["teacher_id"]},
    )
    assert remove_member_response.status_code == 200
    assert remove_member_response.json()["members"] == []


@pytest.mark.asyncio
async def test_publish_targets_preview_returns_structured_blockers(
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
    assert package_response.status_code == 200
    package = package_response.json()

    blocked_preview = await api_client.post(
        "/api/v1/courses/course-api/publish-targets",
        headers={"X-Actor-Id": seeded["teacher_id"]},
        json={"package_id": package["package_id"]},
    )
    assert blocked_preview.status_code == 200
    assert (
        "Review must be approved before assignment publish."
        in blocked_preview.json()["publish_blockers"]
    )

    await _promote_package_for_publish(package["package_id"], seeded["teacher_id"])
    approved_preview = await api_client.post(
        "/api/v1/courses/course-api/publish-targets",
        headers={"X-Actor-Id": seeded["teacher_id"]},
        json={"package_id": package["package_id"]},
    )
    assert approved_preview.status_code == 200
    assert approved_preview.json()["targets"][0]["can_publish"] is False
    assert (
        "Review must be approved before assignment publish."
        in approved_preview.json()["targets"][0]["blockers"]
    )


@pytest.mark.asyncio
async def test_forbidden_cohort_management_returns_403(api_client: AsyncClient) -> None:
    await _seed_api_baseline()

    create_response = await api_client.post(
        "/api/v1/cohorts/",
        headers={"X-Actor-Id": "reviewer-api"},
        json={
            "course_id": "course-api",
            "title": "Forbidden Cohort",
            "status": "draft",
        },
    )
    assert create_response.status_code == 403
