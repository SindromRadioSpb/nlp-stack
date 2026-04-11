from __future__ import annotations

from pathlib import Path

import pytest
import pytest_asyncio
from asgi_lifespan import LifespanManager
from httpx import ASGITransport, AsyncClient

from app.app_factory import create_app
from app.config import reload_settings
from app.container import get_container, reset_container
from infra.db.unit_of_work import SQLAlchemyUnitOfWork


@pytest_asyncio.fixture()
async def api_client(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    db_path = tmp_path / "api-smoke.sqlite3"
    monkeypatch.setenv("DB_DRIVER", "sqlite")
    monkeypatch.setenv("DB_SQLITE_PATH", str(db_path))
    monkeypatch.setenv("APP_AUTO_INIT_DB", "true")
    monkeypatch.setenv("APP_DB_BOOTSTRAP_MODE", "metadata")
    monkeypatch.setenv("APP_DEBUG", "false")

    reload_settings()
    reset_container()
    app = create_app()

    async with LifespanManager(app):
        transport = ASGITransport(app=app)
        async with AsyncClient(
            transport=transport,
            base_url="http://testserver",
        ) as client:
            yield client

    reset_container()
    reload_settings()


async def _seed_api_baseline() -> dict[str, str]:
    session_factory = get_container().session_factory()
    async with SQLAlchemyUnitOfWork(session_factory) as uow:
        organization = await uow.organizations.create(
            organization_id="org-api",
            name="API Org",
            slug="api-org",
        )
        teacher = await uow.users.create(
            user_id="teacher-api",
            organization_id=organization.organization_id,
            email="teacher-api@example.com",
            display_name="Teacher API",
            locale="ru",
            is_active=True,
        )
        await uow.users.create(
            user_id="reviewer-api",
            organization_id=organization.organization_id,
            email="reviewer-api@example.com",
            display_name="Reviewer API",
            locale="ru",
            is_active=True,
        )
        learner = await uow.users.create(
            user_id="learner-api",
            organization_id=organization.organization_id,
            email="learner-api@example.com",
            display_name="Learner API",
            locale="ru",
            is_active=True,
        )
        course = await uow.courses.create(
            course_id="course-api",
            organization_id=organization.organization_id,
            title="Course API",
            description="Seeded course",
            owner_user_id=teacher.user_id,
            status="active",
        )
        module = await uow.modules.create(
            module_id="module-api",
            course_id=course.course_id,
            title="Module API",
            order_index=1,
            target_levels=["A1"],
            target_skills=["reading"],
            status="draft",
        )
        lesson = await uow.lessons.create(
            lesson_id="lesson-api",
            module_id=module.module_id,
            title="Lesson API",
            lesson_type="reading",
            source_mode="document_import",
            publication_status="draft",
            current_version_id=None,
        )
        cohort = await uow.cohorts.create(
            cohort_id="cohort-api",
            course_id=course.course_id,
            title="Cohort API",
            status="active",
        )
        source_document = await uow.source_documents.create(
            document_id="doc-api",
            organization_id=organization.organization_id,
            source_type="pdf",
            title="Document API",
            language_mix="he",
            checksum_sha256="sha-api-doc",
            storage_uri="file:///tmp/api-doc.pdf",
            ingestion_status="parsed",
            parse_confidence=0.97,
            created_by=teacher.user_id,
        )
        await uow.commit()
        return {
            "organization_id": organization.organization_id,
            "teacher_id": teacher.user_id,
            "learner_id": learner.user_id,
            "lesson_id": lesson.lesson_id,
            "cohort_id": cohort.cohort_id,
            "source_document_id": source_document.document_id,
        }


async def _promote_package_for_publish(package_id: str, teacher_id: str) -> str:
    session_factory = get_container().session_factory()
    async with SQLAlchemyUnitOfWork(session_factory) as uow:
        await uow.text_units.upsert(
            text_unit_id="unit-api-1",
            package_id=package_id,
            segment_id=None,
            unit_order=1,
            source_text_he="שלום עולם",
            adapted_text_he="שלום עולם",
            aligned_text_ru="Привет мир",
            text_level="A1",
            readability_score=1.0,
        )
        version = await uow.artifact_versions.create(
            version_id="ver-api-1",
            artifact_type="package",
            artifact_id=package_id,
            parent_version_id=None,
            payload_checksum="sha-api-version",
            diff_summary="Initial publish snapshot",
            created_by=teacher_id,
        )
        await uow.content_packages.update(
            package_id,
            status="published",
            review_state="approved",
            current_version_id=version.version_id,
        )
        await uow.commit()
        return version.version_id


@pytest.mark.asyncio
async def test_app_health_and_auth_smoke(api_client: AsyncClient) -> None:
    health_response = await api_client.get("/api/v1/health/")
    assert health_response.status_code == 200
    assert health_response.json()["database"] == "connected"
    assert health_response.json()["schema_state"] == "ready"

    readiness_response = await api_client.get("/api/v1/health/ready")
    assert readiness_response.status_code == 200
    assert readiness_response.json() == {"status": "ready"}

    unauthorized_response = await api_client.post(
        "/api/v1/courses/",
        json={
            "title": "Unauthorized",
            "description": "Should fail",
            "owner_user_id": "teacher-api",
            "organization_id": "org-api",
        },
    )
    assert unauthorized_response.status_code == 401


@pytest.mark.asyncio
async def test_actor_mismatch_returns_forbidden(api_client: AsyncClient) -> None:
    mismatch_response = await api_client.post(
        "/api/v1/courses/",
        headers={"X-Actor-Id": "teacher-api-1"},
        json={
            "title": "Forbidden",
            "description": "Actor mismatch",
            "owner_user_id": "teacher-api-2",
            "organization_id": "org-api",
        },
    )
    assert mismatch_response.status_code == 403


@pytest.mark.asyncio
async def test_course_status_lifecycle_and_filters(api_client: AsyncClient) -> None:
    seeded = await _seed_api_baseline()

    create_course_response = await api_client.post(
        "/api/v1/courses/",
        headers={"X-Actor-Id": seeded["teacher_id"]},
        json={
            "title": "Lifecycle Course",
            "description": "Status lifecycle",
            "owner_user_id": seeded["teacher_id"],
            "organization_id": seeded["organization_id"],
        },
    )
    assert create_course_response.status_code == 200
    created_course = create_course_response.json()
    assert created_course["status"] == "draft"

    forbidden_status_change = await api_client.post(
        f"/api/v1/courses/{created_course['course_id']}/status",
        headers={"X-Actor-Id": "reviewer-api"},
        json={"status": "active"},
    )
    assert forbidden_status_change.status_code == 403

    activate_response = await api_client.post(
        f"/api/v1/courses/{created_course['course_id']}/status",
        headers={"X-Actor-Id": seeded["teacher_id"]},
        json={"status": "active"},
    )
    assert activate_response.status_code == 200
    assert activate_response.json()["status"] == "active"

    active_list_response = await api_client.get(
        "/api/v1/courses/",
        params={"organization_id": seeded["organization_id"], "status": "active"},
    )
    assert active_list_response.status_code == 200
    assert any(
        item["course_id"] == created_course["course_id"]
        for item in active_list_response.json()
    )

    archive_response = await api_client.post(
        f"/api/v1/courses/{created_course['course_id']}/status",
        headers={"X-Actor-Id": seeded["teacher_id"]},
        json={"status": "archived"},
    )
    assert archive_response.status_code == 200
    assert archive_response.json()["status"] == "archived"

    invalid_transition = await api_client.post(
        f"/api/v1/courses/{created_course['course_id']}/status",
        headers={"X-Actor-Id": seeded["teacher_id"]},
        json={"status": "draft"},
    )
    assert invalid_transition.status_code == 400
    assert "Invalid status transition" in invalid_transition.json()["detail"]

    invalid_filter = await api_client.get(
        "/api/v1/courses/",
        params={"organization_id": seeded["organization_id"], "status": "unknown"},
    )
    assert invalid_filter.status_code == 400
    assert "Unsupported course status" in invalid_filter.json()["detail"]


@pytest.mark.asyncio
async def test_readiness_returns_503_when_schema_is_missing(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    db_path = tmp_path / "api-schema-missing.sqlite3"
    monkeypatch.setenv("DB_DRIVER", "sqlite")
    monkeypatch.setenv("DB_SQLITE_PATH", str(db_path))
    monkeypatch.setenv("APP_AUTO_INIT_DB", "false")
    monkeypatch.setenv("APP_DB_BOOTSTRAP_MODE", "alembic")
    monkeypatch.setenv("APP_DEBUG", "false")

    reload_settings()
    reset_container()
    app = create_app()

    async with LifespanManager(app):
        transport = ASGITransport(app=app)
        async with AsyncClient(
            transport=transport,
            base_url="http://testserver",
        ) as client:
            readiness_response = await client.get("/api/v1/health/ready")
            assert readiness_response.status_code == 503
            assert "schema is not ready" in readiness_response.json()["detail"]

    reset_container()
    reload_settings()


@pytest.mark.asyncio
async def test_api_end_to_end_smoke(api_client: AsyncClient) -> None:
    seeded = await _seed_api_baseline()

    create_course_response = await api_client.post(
        "/api/v1/courses/",
        headers={"X-Actor-Id": seeded["teacher_id"]},
        json={
            "title": "HTTP Course",
            "description": "Created via API",
            "owner_user_id": seeded["teacher_id"],
            "organization_id": seeded["organization_id"],
        },
    )
    assert create_course_response.status_code == 200
    created_course = create_course_response.json()
    assert created_course["title"] == "HTTP Course"

    list_courses_response = await api_client.get(
        "/api/v1/courses/",
        params={"organization_id": seeded["organization_id"]},
    )
    assert list_courses_response.status_code == 200
    assert any(
        item["course_id"] == created_course["course_id"]
        for item in list_courses_response.json()
    )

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

    version_id = await _promote_package_for_publish(
        package_id=package["package_id"],
        teacher_id=seeded["teacher_id"],
    )

    package_detail_response = await api_client.get(
        f"/api/v1/packages/{package['package_id']}"
    )
    assert package_detail_response.status_code == 200
    assert package_detail_response.json()["status"] == "published"

    reading_response = await api_client.get(f"/api/v1/readings/{package['package_id']}")
    assert reading_response.status_code == 200
    assert reading_response.json()["review_state"] == "approved"

    units_response = await api_client.get(
        f"/api/v1/readings/{package['package_id']}/units"
    )
    assert units_response.status_code == 200
    assert len(units_response.json()) == 1

    progress_update_response = await api_client.post(
        f"/api/v1/readings/{package['package_id']}/progress",
        headers={"X-Actor-Id": seeded["learner_id"]},
        json={
            "learner_id": seeded["learner_id"],
            "completion_percent": 35,
            "current_text_unit_id": "unit-api-1",
            "next_recommended_action": "continue_reading",
        },
    )
    assert progress_update_response.status_code == 200
    assert progress_update_response.json()["completion_percent"] == 35

    progress_state_response = await api_client.get(
        f"/api/v1/readings/{package['package_id']}/progress",
        headers={"X-Actor-Id": seeded["learner_id"]},
        params={"learner_id": seeded["learner_id"]},
    )
    assert progress_state_response.status_code == 200
    assert progress_state_response.json()["current_text_unit_id"] == "unit-api-1"

    events_response = await api_client.get(
        f"/api/v1/readings/{package['package_id']}/events",
        headers={"X-Actor-Id": seeded["learner_id"]},
        params={"learner_id": seeded["learner_id"]},
    )
    assert events_response.status_code == 200
    assert any(
        item["event_type"] == "progress_updated" for item in events_response.json()
    )

    rejected_progress_response = await api_client.post(
        f"/api/v1/readings/{package['package_id']}/progress",
        headers={"X-Actor-Id": seeded["learner_id"]},
        json={
            "learner_id": seeded["learner_id"],
            "completion_percent": 120,
            "current_text_unit_id": "unit-api-1",
            "next_recommended_action": "continue_reading",
        },
    )
    assert rejected_progress_response.status_code == 400

    analytics_response = await api_client.get(
        f"/api/v1/analytics/packages/{package['package_id']}/learning",
        headers={"X-Actor-Id": seeded["teacher_id"]},
    )
    assert analytics_response.status_code == 200
    analytics_payload = analytics_response.json()
    assert analytics_payload["package_id"] == package["package_id"]
    assert analytics_payload["learners_with_state"] == 1
    assert analytics_payload["active_learners"] == 1
    assert analytics_payload["event_counts"]["progress_updated"] >= 1
    assert analytics_payload["event_counts"]["progress_update_rejected"] >= 1
    assert analytics_payload["rejected_progress_updates"] >= 1
    assert (
        analytics_payload["last_recommended_action_by_learner"][seeded["learner_id"]]
        == "continue_reading"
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
    assert review_bundle_response.status_code == 200
    review_bundle = review_bundle_response.json()

    inbox_response = await api_client.get(
        "/api/v1/review/inbox",
        params={"queue_type": "publish_approval", "status": "open"},
    )
    assert inbox_response.status_code == 200
    assert any(
        item["review_bundle_id"] == review_bundle["review_bundle_id"]
        for item in inbox_response.json()
    )

    assign_review_response = await api_client.post(
        f"/api/v1/review/bundles/{review_bundle['review_bundle_id']}/assign",
        json={"reviewer_id": "reviewer-api"},
    )
    assert assign_review_response.status_code == 200
    assert assign_review_response.json()["assigned_to"] == "reviewer-api"

    decision_response = await api_client.post(
        f"/api/v1/review/bundles/{review_bundle['review_bundle_id']}/decision",
        headers={"X-Actor-Id": "reviewer-api"},
        json={
            "reviewer_id": "reviewer-api",
            "decision": "approved",
            "comment": "Ready to publish",
        },
    )
    assert decision_response.status_code == 200
    assert decision_response.json()["status"] == "approved"

    assignment_response = await api_client.post(
        "/api/v1/assignments/",
        headers={"X-Actor-Id": seeded["teacher_id"]},
        json={
            "package_id": package["package_id"],
            "package_version_id": version_id,
            "cohort_id": seeded["cohort_id"],
            "title": "Assignment API",
            "due_at": None,
            "grading_mode": "hybrid",
            "created_by": seeded["teacher_id"],
        },
    )
    assert assignment_response.status_code == 200
    assignment = assignment_response.json()
    assert assignment["status"] == "published"

    assignment_detail_response = await api_client.get(
        f"/api/v1/assignments/{assignment['assignment_id']}"
    )
    assert assignment_detail_response.status_code == 200
    assert assignment_detail_response.json()["title"] == "Assignment API"
