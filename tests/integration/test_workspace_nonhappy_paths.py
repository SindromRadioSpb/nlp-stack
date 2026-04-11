from __future__ import annotations

import pytest
from httpx import AsyncClient

from tests.integration.test_api_smoke import (
    _promote_package_for_publish,
    _seed_api_baseline,
    _set_package_review_state,
)


@pytest.mark.asyncio
async def test_student_workspace_distinguishes_not_published_from_review_blocked(
    api_client: AsyncClient,
) -> None:
    seeded = await _seed_api_baseline()

    draft_response = await api_client.post(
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
    draft_package = draft_response.json()

    draft_workspace = await api_client.get(
        f"/workspace/student/{seeded['learner_id']}/readings/{draft_package['package_id']}"
    )
    assert draft_workspace.status_code == 403
    assert "Package is not published yet" in draft_workspace.text
    assert (
        "Student reading stays blocked until the package is explicitly published."
        in (draft_workspace.text)
    )

    blocked_response = await api_client.post(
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
    blocked_package = blocked_response.json()
    await _promote_package_for_publish(
        blocked_package["package_id"], seeded["teacher_id"]
    )
    await _set_package_review_state(blocked_package["package_id"], "changes_requested")

    blocked_workspace = await api_client.get(
        f"/workspace/student/{seeded['learner_id']}/readings/{blocked_package['package_id']}"
    )
    assert blocked_workspace.status_code == 403
    assert "Package is blocked by review" in blocked_workspace.text
    assert "latest review outcome still prevents learner visibility" in (
        blocked_workspace.text
    )


@pytest.mark.asyncio
async def test_reviewer_empty_inbox_remains_operational_signal(
    api_client: AsyncClient,
) -> None:
    await _seed_api_baseline()

    response = await api_client.get("/workspace/reviewer/reviewer-api")
    assert response.status_code == 200
    assert "No review bundles are assigned" in response.text
    assert "governance inbox becomes active" in response.text
