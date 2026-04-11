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
            review_state="pending",
            current_version_id=version.version_id,
        )
        await uow.commit()
        return version.version_id


async def _set_package_review_state(package_id: str, review_state: str) -> None:
    session_factory = get_container().session_factory()
    async with SQLAlchemyUnitOfWork(session_factory) as uow:
        await uow.content_packages.update(package_id, review_state=review_state)
        await uow.commit()


async def _create_glossary_scope(
    scope_id: str, owner_ref_id: str, created_by: str
) -> None:
    session_factory = get_container().session_factory()
    async with SQLAlchemyUnitOfWork(session_factory) as uow:
        await uow.glossary_scopes.create(
            scope_id=scope_id,
            scope_type="lesson",
            owner_ref_id=owner_ref_id,
            created_by=created_by,
        )
        await uow.commit()


async def _get_audit_event_types(
    *,
    artifact_type: str,
    artifact_id: str,
) -> list[str]:
    session_factory = get_container().session_factory()
    async with SQLAlchemyUnitOfWork(session_factory) as uow:
        rows = await uow.audit.get_for_artifact(
            artifact_type=artifact_type,
            artifact_id=artifact_id,
            limit=200,
            offset=0,
        )
        return [row.event_type for row in rows]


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
async def test_reading_package_glossary_behaviour_matrix(
    api_client: AsyncClient,
) -> None:
    seeded = await _seed_api_baseline()
    await _create_glossary_scope(
        scope_id="scope-api-lesson",
        owner_ref_id=seeded["lesson_id"],
        created_by=seeded["teacher_id"],
    )

    draft_package_response = await api_client.post(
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
    assert draft_package_response.status_code == 200
    draft_package = draft_package_response.json()

    draft_reading_response = await api_client.get(
        f"/api/v1/readings/{draft_package['package_id']}"
    )
    assert draft_reading_response.status_code == 403

    invalid_create_package = await api_client.post(
        "/api/v1/packages/",
        headers={"X-Actor-Id": seeded["teacher_id"]},
        json={
            "lesson_id": seeded["lesson_id"],
            "source_document_id": "missing-doc",
            "package_kind": "reading",
            "target_level": "A1",
            "created_by": seeded["teacher_id"],
        },
    )
    assert invalid_create_package.status_code == 400

    missing_package_detail = await api_client.get("/api/v1/packages/missing-package")
    assert missing_package_detail.status_code == 404

    forbidden_adapt = await api_client.post(
        f"/api/v1/packages/{draft_package['package_id']}/adapt",
        headers={"X-Actor-Id": "reviewer-api"},
        json={"target_level": "A2"},
    )
    assert forbidden_adapt.status_code == 403

    resolved_missing_package = await api_client.get(
        "/api/v1/glossary/package/missing-package/resolved"
    )
    assert resolved_missing_package.status_code == 404

    extract_candidates_forbidden = await api_client.post(
        "/api/v1/glossary/candidates",
        headers={"X-Actor-Id": "reviewer-api"},
        params={"package_id": draft_package["package_id"]},
    )
    assert extract_candidates_forbidden.status_code == 403

    extract_candidates_missing = await api_client.post(
        "/api/v1/glossary/candidates",
        headers={"X-Actor-Id": seeded["teacher_id"]},
        params={"package_id": "missing-package"},
    )
    assert extract_candidates_missing.status_code == 404

    create_entry_missing_scope = await api_client.post(
        "/api/v1/glossary/entries",
        headers={"X-Actor-Id": seeded["teacher_id"]},
        json={
            "scope_id": "missing-scope",
            "source_term_he": "שלום",
            "normalized_term_he": "שלום",
            "target_term_ru": "привет",
            "explanation_ru": "test",
            "owner_user_id": seeded["teacher_id"],
        },
    )
    assert create_entry_missing_scope.status_code == 404

    created_entry_response = await api_client.post(
        "/api/v1/glossary/entries",
        headers={"X-Actor-Id": seeded["teacher_id"]},
        json={
            "scope_id": "scope-api-lesson",
            "source_term_he": "עולם",
            "normalized_term_he": "עולם",
            "target_term_ru": "мир",
            "explanation_ru": "term",
            "owner_user_id": seeded["teacher_id"],
        },
    )
    assert created_entry_response.status_code == 200
    created_entry = created_entry_response.json()

    approve_forbidden = await api_client.patch(
        f"/api/v1/glossary/entries/{created_entry['glossary_entry_id']}",
        headers={"X-Actor-Id": "reviewer-api"},
        json={"target_term_ru": "мир", "explanation_ru": "approved"},
    )
    assert approve_forbidden.status_code == 403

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
    await _promote_package_for_publish(package["package_id"], seeded["teacher_id"])

    cross_entity_analysis = await api_client.get(
        f"/api/v1/readings/{package['package_id']}/units/unit-not-from-package/analysis"
    )
    assert cross_entity_analysis.status_code == 400

    invalid_glossary_limit = await api_client.get(
        "/api/v1/glossary/entries",
        params={"query": "мир", "scope_ids": "scope-api-lesson", "limit": 500},
    )
    assert invalid_glossary_limit.status_code == 422


@pytest.mark.asyncio
async def test_review_publish_invariants_and_audit_coverage(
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
    version_id = await _promote_package_for_publish(
        package["package_id"], seeded["teacher_id"]
    )

    assignment_without_approval = await api_client.post(
        "/api/v1/assignments/",
        headers={"X-Actor-Id": seeded["teacher_id"]},
        json={
            "package_id": package["package_id"],
            "package_version_id": version_id,
            "cohort_id": seeded["cohort_id"],
            "title": "Blocked assignment",
            "due_at": None,
            "grading_mode": "hybrid",
            "created_by": seeded["teacher_id"],
        },
    )
    assert assignment_without_approval.status_code == 400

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

    assign_response = await api_client.post(
        f"/api/v1/review/bundles/{review_bundle['review_bundle_id']}/assign",
        headers={"X-Actor-Id": seeded["teacher_id"]},
        json={"reviewer_id": "reviewer-api"},
    )
    assert assign_response.status_code == 200

    decision_by_unassigned = await api_client.post(
        f"/api/v1/review/bundles/{review_bundle['review_bundle_id']}/decision",
        headers={"X-Actor-Id": seeded["teacher_id"]},
        json={
            "reviewer_id": seeded["teacher_id"],
            "decision": "approved",
            "comment": "should fail",
        },
    )
    assert decision_by_unassigned.status_code == 403

    invalid_decision = await api_client.post(
        f"/api/v1/review/bundles/{review_bundle['review_bundle_id']}/decision",
        headers={"X-Actor-Id": "reviewer-api"},
        json={
            "reviewer_id": "reviewer-api",
            "decision": "unknown",
            "comment": "bad decision",
        },
    )
    assert invalid_decision.status_code == 400

    approved_decision = await api_client.post(
        f"/api/v1/review/bundles/{review_bundle['review_bundle_id']}/decision",
        headers={"X-Actor-Id": "reviewer-api"},
        json={
            "reviewer_id": "reviewer-api",
            "decision": "approved",
            "comment": "approved",
        },
    )
    assert approved_decision.status_code == 200

    assignment_after_approval = await api_client.post(
        "/api/v1/assignments/",
        headers={"X-Actor-Id": seeded["teacher_id"]},
        json={
            "package_id": package["package_id"],
            "package_version_id": version_id,
            "cohort_id": seeded["cohort_id"],
            "title": "Published assignment",
            "due_at": None,
            "grading_mode": "hybrid",
            "created_by": seeded["teacher_id"],
        },
    )
    assert assignment_after_approval.status_code == 200
    assignment = assignment_after_approval.json()

    package_audit_events = await _get_audit_event_types(
        artifact_type="package",
        artifact_id=package["package_id"],
    )
    assert "review_bundle_created" in package_audit_events
    assert "review_bundle_assigned" in package_audit_events
    assert "review_decision_submitted" in package_audit_events

    assignment_audit_events = await _get_audit_event_types(
        artifact_type="assignment",
        artifact_id=assignment["assignment_id"],
    )
    assert "assignment_published" in assignment_audit_events


@pytest.mark.asyncio
async def test_reading_workspace_payload_alignment_runtime_contract(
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
    await _promote_package_for_publish(package["package_id"], seeded["teacher_id"])

    package_payload = (
        await api_client.get(f"/api/v1/readings/{package['package_id']}")
    ).json()
    assert {"package_id", "status", "review_state", "target_level"}.issubset(
        package_payload.keys()
    )

    units_payload = (
        await api_client.get(f"/api/v1/readings/{package['package_id']}/units")
    ).json()
    assert len(units_payload) == 1
    assert {
        "text_unit_id",
        "package_id",
        "unit_order",
        "source_text_he",
        "aligned_text_ru",
    }.issubset(units_payload[0].keys())

    missing_state_response = await api_client.get(
        f"/api/v1/readings/{package['package_id']}/progress",
        headers={"X-Actor-Id": seeded["learner_id"]},
        params={"learner_id": seeded["learner_id"]},
    )
    assert missing_state_response.status_code == 404

    update_progress_response = await api_client.post(
        f"/api/v1/readings/{package['package_id']}/progress",
        headers={"X-Actor-Id": seeded["learner_id"]},
        json={
            "learner_id": seeded["learner_id"],
            "completion_percent": 55,
            "current_text_unit_id": "unit-api-1",
            "next_recommended_action": "practice",
        },
    )
    assert update_progress_response.status_code == 200
    progress_payload = update_progress_response.json()
    assert {
        "learner_id",
        "package_id",
        "completion_percent",
        "current_text_unit_id",
        "next_recommended_action",
    }.issubset(progress_payload.keys())

    events_payload = (
        await api_client.get(
            f"/api/v1/readings/{package['package_id']}/events",
            headers={"X-Actor-Id": seeded["learner_id"]},
            params={"learner_id": seeded["learner_id"]},
        )
    ).json()
    assert events_payload
    assert {"event_type", "event_payload", "package_id", "learner_id"}.issubset(
        events_payload[0].keys()
    )


@pytest.mark.asyncio
async def test_teacher_authoring_payload_alignment_runtime_contract(
    api_client: AsyncClient,
) -> None:
    seeded = await _seed_api_baseline()
    await _create_glossary_scope(
        scope_id="scope-api-teacher",
        owner_ref_id=seeded["lesson_id"],
        created_by=seeded["teacher_id"],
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

    context_response = await api_client.get(
        f"/api/v1/packages/{package['package_id']}/authoring-context",
        headers={"X-Actor-Id": seeded["teacher_id"]},
    )
    assert context_response.status_code == 200
    context = context_response.json()
    assert context["source_ingestion_state"] == "parsed"
    assert context["glossary_readiness"]["candidate_count"] == 0
    assert context["assignment_publish_prerequisites"]["has_current_version"] is False
    assert context["assignment_publish_prerequisites"]["review_is_approved"] is False
    assert (
        context["assignment_publish_prerequisites"]["can_publish_assignment"] is False
    )

    forbidden_context_response = await api_client.get(
        f"/api/v1/packages/{package['package_id']}/authoring-context",
        headers={"X-Actor-Id": "reviewer-api"},
    )
    assert forbidden_context_response.status_code == 403

    missing_context_response = await api_client.get(
        "/api/v1/packages/missing-package/authoring-context",
        headers={"X-Actor-Id": seeded["teacher_id"]},
    )
    assert missing_context_response.status_code == 404

    await _promote_package_for_publish(package["package_id"], seeded["teacher_id"])
    await _set_package_review_state(package["package_id"], "approved")

    approved_context_response = await api_client.get(
        f"/api/v1/packages/{package['package_id']}/authoring-context",
        headers={"X-Actor-Id": seeded["teacher_id"]},
    )
    assert approved_context_response.status_code == 200
    approved_context = approved_context_response.json()
    assert approved_context["assignment_publish_prerequisites"]["has_current_version"]
    assert approved_context["assignment_publish_prerequisites"]["review_is_approved"]
    assert approved_context["assignment_publish_prerequisites"][
        "package_status_is_published"
    ]
    assert approved_context["assignment_publish_prerequisites"][
        "can_publish_assignment"
    ]


@pytest.mark.asyncio
async def test_reviewer_governance_payload_alignment_runtime_contract(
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
    assert review_bundle_response.status_code == 200
    review_bundle = review_bundle_response.json()

    assign_response = await api_client.post(
        f"/api/v1/review/bundles/{review_bundle['review_bundle_id']}/assign",
        headers={"X-Actor-Id": seeded["teacher_id"]},
        json={"reviewer_id": "reviewer-api"},
    )
    assert assign_response.status_code == 200

    context_response = await api_client.get(
        f"/api/v1/review/bundles/{review_bundle['review_bundle_id']}/context",
        headers={"X-Actor-Id": "reviewer-api"},
    )
    assert context_response.status_code == 200
    context = context_response.json()
    assert context["bundle"]["review_bundle_id"] == review_bundle["review_bundle_id"]
    assert version_id in context["version_lineage"]
    assert context["decision_preconditions"]["is_open"] is True
    assert context["decision_preconditions"]["has_assignee"] is True
    assert context["decision_preconditions"]["artifact_is_package"] is True
    assert context["decision_preconditions"]["has_version_history"] is True
    assert context["decision_preconditions"]["decision_allowed_for_assignee"] is True
    assert "review_bundle_created" in context["audit_event_types_recent"]
    assert "review_bundle_assigned" in context["audit_event_types_recent"]
    assert context["latest_decision"] is None

    decision_response = await api_client.post(
        f"/api/v1/review/bundles/{review_bundle['review_bundle_id']}/decision",
        headers={"X-Actor-Id": "reviewer-api"},
        json={
            "reviewer_id": "reviewer-api",
            "decision": "approved",
            "comment": "ready",
        },
    )
    assert decision_response.status_code == 200

    closed_context_response = await api_client.get(
        f"/api/v1/review/bundles/{review_bundle['review_bundle_id']}/context",
        headers={"X-Actor-Id": "reviewer-api"},
    )
    assert closed_context_response.status_code == 200
    closed_context = closed_context_response.json()
    assert closed_context["bundle"]["status"] == "approved"
    assert closed_context["latest_decision"] == "approved"
    assert closed_context["decision_preconditions"]["is_open"] is False
    assert (
        closed_context["decision_preconditions"]["decision_allowed_for_assignee"]
        is False
    )
    assert "review_decision_submitted" in closed_context["audit_event_types_recent"]

    missing_context_response = await api_client.get(
        "/api/v1/review/bundles/missing-bundle/context",
        headers={"X-Actor-Id": seeded["teacher_id"]},
    )
    assert missing_context_response.status_code == 404


@pytest.mark.asyncio
async def test_student_home_workspace_shows_empty_state_without_published_packages(
    api_client: AsyncClient,
) -> None:
    seeded = await _seed_api_baseline()

    response = await api_client.get(f"/workspace/student/{seeded['learner_id']}")
    assert response.status_code == 200
    assert "No published reading packages yet" in response.text
    assert "teacher needs to publish the first package" in response.text
    assert "No SRS cards are due yet" in response.text


@pytest.mark.asyncio
async def test_student_reading_workspace_vertical_slice_runtime_surface(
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
    await _promote_package_for_publish(package["package_id"], seeded["teacher_id"])

    await api_client.post(
        f"/api/v1/readings/{package['package_id']}/progress",
        headers={"X-Actor-Id": seeded["learner_id"]},
        json={
            "learner_id": seeded["learner_id"],
            "completion_percent": 35,
            "current_text_unit_id": "unit-api-1",
            "next_recommended_action": "continue_reading",
        },
    )

    home_response = await api_client.get(f"/workspace/student/{seeded['learner_id']}")
    assert home_response.status_code == 200
    assert "Continue learning" in home_response.text
    assert package["package_id"] in home_response.text

    workspace_response = await api_client.get(
        f"/workspace/student/{seeded['learner_id']}/readings/{package['package_id']}"
    )
    assert workspace_response.status_code == 200
    assert "Reading Workspace" in workspace_response.text
    assert "Progress" in workspace_response.text
    assert "שלום עולם" in workspace_response.text
    assert "Привет мир" in workspace_response.text
    assert "review: pending" in workspace_response.text
    assert "current_text_unit_id" not in workspace_response.text


@pytest.mark.asyncio
async def test_student_reading_workspace_returns_honest_error_for_unpublished_package(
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

    workspace_response = await api_client.get(
        f"/workspace/student/{seeded['learner_id']}/readings/{package['package_id']}"
    )
    assert workspace_response.status_code == 403
    assert "Package is not published yet" in workspace_response.text
    assert "Student reading is available only after the package is published." in (
        workspace_response.text
    )


@pytest.mark.asyncio
async def test_srs_queue_and_next_action_repeatable_loop(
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
    await _promote_package_for_publish(package["package_id"], seeded["teacher_id"])

    initial_queue_response = await api_client.get(
        "/api/v1/readings/srs/queue",
        headers={"X-Actor-Id": seeded["learner_id"]},
        params={"learner_id": seeded["learner_id"]},
    )
    assert initial_queue_response.status_code == 200
    assert initial_queue_response.json() == []

    progress_response = await api_client.post(
        f"/api/v1/readings/{package['package_id']}/progress",
        headers={"X-Actor-Id": seeded["learner_id"]},
        json={
            "learner_id": seeded["learner_id"],
            "completion_percent": 100,
            "current_text_unit_id": "unit-api-1",
            "next_recommended_action": "review_due",
        },
    )
    assert progress_response.status_code == 200
    assert progress_response.json()["next_recommended_action"] == "review_due"

    queue_response = await api_client.get(
        "/api/v1/readings/srs/queue",
        headers={"X-Actor-Id": seeded["learner_id"]},
        params={
            "learner_id": seeded["learner_id"],
            "package_id": package["package_id"],
        },
    )
    assert queue_response.status_code == 200
    queue_payload = queue_response.json()
    assert len(queue_payload) == 1
    assert queue_payload[0]["source_ref_id"] == "unit-api-1"

    home_response = await api_client.get(f"/workspace/student/{seeded['learner_id']}")
    assert home_response.status_code == 200
    assert "unit-api-1" in home_response.text

    invalid_review_response = await api_client.post(
        f"/api/v1/readings/srs/{queue_payload[0]['srs_card_id']}/review",
        headers={"X-Actor-Id": seeded["learner_id"]},
        json={
            "learner_id": seeded["learner_id"],
            "outcome": "invalid",
        },
    )
    assert invalid_review_response.status_code == 400

    review_response = await api_client.post(
        f"/api/v1/readings/srs/{queue_payload[0]['srs_card_id']}/review",
        headers={"X-Actor-Id": seeded["learner_id"]},
        json={
            "learner_id": seeded["learner_id"],
            "outcome": "good",
        },
    )
    assert review_response.status_code == 200

    queue_after_review_response = await api_client.get(
        "/api/v1/readings/srs/queue",
        headers={"X-Actor-Id": seeded["learner_id"]},
        params={
            "learner_id": seeded["learner_id"],
            "package_id": package["package_id"],
        },
    )
    assert queue_after_review_response.status_code == 200
    assert queue_after_review_response.json() == []

    state_after_review_response = await api_client.get(
        f"/api/v1/readings/{package['package_id']}/progress",
        headers={"X-Actor-Id": seeded["learner_id"]},
        params={"learner_id": seeded["learner_id"]},
    )
    assert state_after_review_response.status_code == 200
    assert state_after_review_response.json()["next_recommended_action"] == (
        "continue_reading"
    )

    events_response = await api_client.get(
        f"/api/v1/readings/{package['package_id']}/events",
        headers={"X-Actor-Id": seeded["learner_id"]},
        params={"learner_id": seeded["learner_id"]},
    )
    assert events_response.status_code == 200
    event_types = {item["event_type"] for item in events_response.json()}
    assert "srs_card_queued" in event_types
    assert "srs_review_recorded" in event_types


@pytest.mark.asyncio
async def test_teacher_home_workspace_shows_authoring_entrypoints(
    api_client: AsyncClient,
) -> None:
    seeded = await _seed_api_baseline()

    response = await api_client.get(f"/workspace/teacher/{seeded['teacher_id']}")
    assert response.status_code == 200
    assert "Teacher Workspace" in response.text
    assert "Teacher Import / Package Creation" in response.text
    assert "Create package from source" in response.text
    assert seeded["source_document_id"] in response.text


@pytest.mark.asyncio
async def test_teacher_authoring_workspace_production_shell_runtime_surface(
    api_client: AsyncClient,
) -> None:
    seeded = await _seed_api_baseline()

    create_response = await api_client.post(
        f"/workspace/teacher/{seeded['teacher_id']}/packages/create",
        data={
            "source_document_id": seeded["source_document_id"],
            "target_level": "A1",
            "lesson_id": seeded["lesson_id"],
        },
        follow_redirects=True,
    )
    assert create_response.status_code == 200
    assert "Teacher Authoring Workspace" in create_response.text
    assert "Source ingestion" in create_response.text
    assert "Glossary readiness" in create_response.text
    assert "Publish blockers" in create_response.text
    assert "parsed" in create_response.text
    assert "Create a current version snapshot before assignment publish." in (
        create_response.text
    )

    extract_response = await api_client.post(
        f"{create_response.url.path}/extract-candidates",
        follow_redirects=True,
    )
    assert extract_response.status_code == 200
    assert "Glossary candidates extracted" in extract_response.text


@pytest.mark.asyncio
async def test_teacher_authoring_workspace_returns_honest_permission_error(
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

    response = await api_client.get(
        f"/workspace/teacher/reviewer-api/packages/{package['package_id']}"
    )
    assert response.status_code == 403
    assert "Package is outside this authoring scope" in response.text
    assert "Only the package creator can open this authoring shell." in response.text


@pytest.mark.asyncio
async def test_reviewer_home_workspace_shows_review_inbox(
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
    assert review_bundle_response.status_code == 200
    review_bundle = review_bundle_response.json()

    assign_response = await api_client.post(
        f"/api/v1/review/bundles/{review_bundle['review_bundle_id']}/assign",
        headers={"X-Actor-Id": seeded["teacher_id"]},
        json={"reviewer_id": "reviewer-api"},
    )
    assert assign_response.status_code == 200

    response = await api_client.get("/workspace/reviewer/reviewer-api")
    assert response.status_code == 200
    assert "Reviewer Workspace" in response.text
    assert "Governance shell over verified review contracts" in response.text
    assert review_bundle["review_bundle_id"] in response.text


@pytest.mark.asyncio
async def test_reviewer_governance_workspace_runtime_surface_and_decision_flow(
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
    assert review_bundle_response.status_code == 200
    review_bundle = review_bundle_response.json()

    assign_response = await api_client.post(
        f"/api/v1/review/bundles/{review_bundle['review_bundle_id']}/assign",
        headers={"X-Actor-Id": seeded["teacher_id"]},
        json={"reviewer_id": "reviewer-api"},
    )
    assert assign_response.status_code == 200

    workspace_response = await api_client.get(
        f"/workspace/reviewer/reviewer-api/bundles/{review_bundle['review_bundle_id']}"
    )
    assert workspace_response.status_code == 200
    assert "Reviewer / Governance Workspace" in workspace_response.text
    assert "Decision Preconditions" in workspace_response.text
    assert "Decision consequence preview" in workspace_response.text
    assert "review_bundle_created" in workspace_response.text

    decision_response = await api_client.post(
        f"/workspace/reviewer/reviewer-api/bundles/{review_bundle['review_bundle_id']}/decision",
        data={
            "decision": "approved",
            "comment": "ready for publish",
        },
        follow_redirects=True,
    )
    assert decision_response.status_code == 200
    assert "Decision submitted. Bundle status: approved." in decision_response.text
    assert "Bundle approved" in decision_response.text


@pytest.mark.asyncio
async def test_reviewer_governance_workspace_returns_honest_permission_error(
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
    assert review_bundle_response.status_code == 200
    review_bundle = review_bundle_response.json()

    assign_response = await api_client.post(
        f"/api/v1/review/bundles/{review_bundle['review_bundle_id']}/assign",
        headers={"X-Actor-Id": seeded["teacher_id"]},
        json={"reviewer_id": "reviewer-api"},
    )
    assert assign_response.status_code == 200

    response = await api_client.get(
        f"/workspace/reviewer/teacher-api/bundles/{review_bundle['review_bundle_id']}"
    )
    assert response.status_code == 403
    assert "Bundle is outside this governance scope" in response.text
    assert "Only the assigned reviewer can open this governance shell." in (
        response.text
    )


@pytest.mark.asyncio
async def test_cross_role_lifecycle_visibility_is_stitched_across_shells(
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
    assert review_bundle_response.status_code == 200
    review_bundle = review_bundle_response.json()

    assign_response = await api_client.post(
        f"/api/v1/review/bundles/{review_bundle['review_bundle_id']}/assign",
        headers={"X-Actor-Id": seeded["teacher_id"]},
        json={"reviewer_id": "reviewer-api"},
    )
    assert assign_response.status_code == 200

    teacher_before_review = await api_client.get(
        f"/workspace/teacher/{seeded['teacher_id']}/packages/{package['package_id']}"
    )
    assert teacher_before_review.status_code == 200
    assert "Cross-role lifecycle visibility" in teacher_before_review.text
    assert review_bundle["review_bundle_id"] in teacher_before_review.text
    assert (
        "Publish remains blocked until review approval and current version are present."
        in teacher_before_review.text
    )
    assert "Learner-visible now via 0 published assignment(s)." in (
        teacher_before_review.text
    )

    reviewer_decision = await api_client.post(
        f"/workspace/reviewer/reviewer-api/bundles/{review_bundle['review_bundle_id']}/decision",
        data={"decision": "approved", "comment": "ready"},
        follow_redirects=True,
    )
    assert reviewer_decision.status_code == 200
    assert "Cross-role consequence visibility" in reviewer_decision.text
    assert "Assignment publish can proceed." in reviewer_decision.text

    assignment_response = await api_client.post(
        "/api/v1/assignments/",
        headers={"X-Actor-Id": seeded["teacher_id"]},
        json={
            "package_id": package["package_id"],
            "package_version_id": version_id,
            "cohort_id": seeded["cohort_id"],
            "title": "Lifecycle assignment",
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
            "completion_percent": 25,
            "current_text_unit_id": "unit-api-1",
            "next_recommended_action": "continue_reading",
        },
    )

    teacher_after_progress = await api_client.get(
        f"/workspace/teacher/{seeded['teacher_id']}/packages/{package['package_id']}"
    )
    assert teacher_after_progress.status_code == 200
    assert "Learner-visible now via 1 published assignment(s)." in (
        teacher_after_progress.text
    )
    assert "1 active learner(s), 1 learner state snapshot(s)" in (
        teacher_after_progress.text
    )

    student_workspace = await api_client.get(
        f"/workspace/student/{seeded['learner_id']}/readings/{package['package_id']}"
    )
    assert student_workspace.status_code == 200
    assert "Cross-role visibility" in student_workspace.text
    assert "Learner-visible now via 1 published assignment(s)." in (
        student_workspace.text
    )
    assert "Assignment publish can proceed." in student_workspace.text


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
    assert reading_response.json()["review_state"] == "pending"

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
        headers={"X-Actor-Id": seeded["teacher_id"]},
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
