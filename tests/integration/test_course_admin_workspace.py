from __future__ import annotations

import pytest
from httpx import AsyncClient

from tests.integration.test_api_smoke import _seed_api_baseline


@pytest.mark.asyncio
async def test_course_admin_workspace_routes_open_operational_surfaces(
    api_client: AsyncClient,
) -> None:
    seeded = await _seed_api_baseline()

    home = await api_client.get(f"/workspace/course-admin/{seeded['teacher_id']}")
    assert home.status_code == 200
    assert "Course / Admin Workspace" in home.text
    assert "Open course workspace" in home.text

    course_workspace = await api_client.get(
        f"/workspace/course-admin/{seeded['teacher_id']}/courses/course-api"
    )
    assert course_workspace.status_code == 200
    assert "Course operations" in course_workspace.text
    assert "Operational summary" in course_workspace.text

    cohort_workspace = await api_client.get(
        f"/workspace/course-admin/{seeded['teacher_id']}/cohorts/cohort-api"
    )
    assert cohort_workspace.status_code == 200
    assert "Cohort operations" in cohort_workspace.text
    assert "Assignment reach" in cohort_workspace.text

    library_workspace = await api_client.get(
        f"/workspace/admin/{seeded['teacher_id']}/library"
    )
    assert library_workspace.status_code == 200
    assert "Admin / Library Workspace" in library_workspace.text
    assert "Shared library" in library_workspace.text


@pytest.mark.asyncio
async def test_course_workspace_returns_permission_error_for_non_owner(
    api_client: AsyncClient,
) -> None:
    await _seed_api_baseline()
    response = await api_client.get(
        "/workspace/course-admin/reviewer-api/courses/course-api"
    )
    assert response.status_code == 403
    assert "Only the course owner can open this course workspace." in response.text
