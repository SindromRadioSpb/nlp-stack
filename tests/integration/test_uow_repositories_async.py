from __future__ import annotations

import asyncio
from pathlib import Path

import pytest
import pytest_asyncio
from sqlalchemy import event, select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import joinedload, selectinload

from infra.db.base import Base
from infra.db import models as _models  # noqa: F401
from infra.db.models.content_models import ContentPackage
from infra.db.models.glossary_models import TermCandidate
from infra.db.unit_of_work import SQLAlchemyUnitOfWork


async def _wait(coro, timeout: float = 10.0):
    return await asyncio.wait_for(coro, timeout=timeout)


@pytest_asyncio.fixture()
async def session_factory(tmp_path: Path):
    db_path = tmp_path / "test.sqlite3"
    url = f"sqlite+aiosqlite:///{db_path.as_posix()}"
    engine = create_async_engine(url, future=True, echo=False)

    @event.listens_for(engine.sync_engine, "connect")
    def _set_sqlite_pragma(dbapi_connection, connection_record):  # type: ignore[no-untyped-def]
        _ = connection_record
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    factory = async_sessionmaker(
        bind=engine, class_=AsyncSession, autoflush=False, expire_on_commit=False
    )
    try:
        yield factory
    finally:
        await engine.dispose()


async def _seed_core(uow: SQLAlchemyUnitOfWork) -> dict[str, str]:
    org = await uow.organizations.create(
        organization_id="org-1", name="Org", slug="org"
    )
    teacher = await uow.users.create(
        user_id="user-teacher",
        organization_id=org.organization_id,
        email="teacher@example.com",
        display_name="Teacher",
        locale="ru",
        is_active=True,
    )
    learner = await uow.users.create(
        user_id="user-learner",
        organization_id=org.organization_id,
        email="learner@example.com",
        display_name="Learner",
        locale="ru",
        is_active=True,
    )
    role = await uow.roles.create(
        role_id="role-student", code="student", title="Student"
    )
    await uow.user_roles.create(
        user_role_id="ur-1", user_id=learner.user_id, role_id=role.role_id
    )

    course = await uow.courses.create(
        course_id="course-1",
        organization_id=org.organization_id,
        title="Course",
        description="desc",
        owner_user_id=teacher.user_id,
        status="active",
    )
    module = await uow.modules.create(
        module_id="module-1",
        course_id=course.course_id,
        title="Module",
        order_index=1,
        target_levels=["A1"],
        target_skills=["reading"],
        status="draft",
    )
    lesson = await uow.lessons.create(
        lesson_id="lesson-1",
        module_id=module.module_id,
        title="Lesson",
        lesson_type="reading",
        source_mode="document_import",
        publication_status="draft",
        current_version_id=None,
    )
    cohort = await uow.cohorts.create(
        cohort_id="cohort-1",
        course_id=course.course_id,
        title="Cohort",
        status="active",
    )
    await uow.cohort_members.create(
        cohort_member_id="cm-1", cohort_id=cohort.cohort_id, learner_id=learner.user_id
    )

    src = await uow.source_documents.create(
        document_id="doc-1",
        organization_id=org.organization_id,
        source_type="pdf",
        title="Doc",
        language_mix="he",
        checksum_sha256="sha-doc-1",
        storage_uri="file:///tmp/doc.pdf",
        ingestion_status="parsed",
        parse_confidence=0.91,
        created_by=teacher.user_id,
    )
    await uow.document_segments.create(
        segment_id="seg-1",
        document_id=src.document_id,
        page_no=1,
        order_index=1,
        segment_type="paragraph",
        raw_text="שלום",
        normalized_text="שלום",
        layout_bbox={"x": 1},
        confidence=0.95,
    )
    pkg = await uow.content_packages.create(
        package_id="pkg-1",
        lesson_id=lesson.lesson_id,
        source_document_id=src.document_id,
        package_kind="reading",
        target_level="A1",
        domain_tag=None,
        status="parsed",
        review_state="pending",
        current_version_id=None,
        created_by=teacher.user_id,
    )
    await uow.text_units.upsert(
        text_unit_id="tu-1",
        package_id=pkg.package_id,
        segment_id="seg-1",
        unit_order=1,
        source_text_he="שלום",
        adapted_text_he="שלום",
        aligned_text_ru="привет",
        text_level="A1",
        readability_score=1.0,
    )
    await uow.text_units.upsert(
        text_unit_id="tu-2",
        package_id=pkg.package_id,
        segment_id=None,
        unit_order=2,
        source_text_he="עולם",
        adapted_text_he=None,
        aligned_text_ru="мир",
        text_level="A1",
        readability_score=1.1,
    )

    await uow.glossary_scopes.create(
        scope_id="scope-global",
        scope_type="global",
        owner_ref_id="global",
        created_by=teacher.user_id,
    )
    scope_lesson = await uow.glossary_scopes.create(
        scope_id="scope-lesson",
        scope_type="lesson",
        owner_ref_id=lesson.lesson_id,
        created_by=teacher.user_id,
    )
    await uow.glossary_entries.create(
        glossary_entry_id="ge-1",
        scope_id=scope_lesson.scope_id,
        source_term_he="שלום",
        normalized_term_he="שלום",
        target_term_ru="привет",
        explanation_ru="basic",
        domain_tag=None,
        status="approved",
        provenance=None,
        owner_user_id=teacher.user_id,
    )
    await uow.term_candidates.upsert(
        term_candidate_id="tc-1",
        package_id=pkg.package_id,
        source_term_he="עולם",
        normalized_term_he="עולם",
        candidate_translation_ru="мир",
        confidence=0.9,
        candidate_status="new",
    )

    version = await uow.artifact_versions.create(
        version_id="ver-1",
        artifact_type="package",
        artifact_id=pkg.package_id,
        parent_version_id=None,
        payload_checksum="sha-v1",
        diff_summary="init",
        created_by=teacher.user_id,
    )
    await uow.content_packages.update_version(pkg.package_id, version.version_id)

    await uow.review_bundles.create(
        review_bundle_id="rb-1",
        artifact_type="package",
        artifact_id=pkg.package_id,
        queue_type="publish_approval",
        status="open",
        severity="normal",
        assigned_to=None,
        created_by=teacher.user_id,
    )

    assignment = await uow.assignments.create(
        assignment_id="as-1",
        package_id=pkg.package_id,
        package_version_id=version.version_id,
        cohort_id=cohort.cohort_id,
        title="HW1",
        due_at=None,
        visibility_mode="cohort",
        status="published",
        grading_mode="manual",
        created_by=teacher.user_id,
    )
    await uow.submissions.create(
        submission_id="sub-1",
        assignment_id=assignment.assignment_id,
        learner_id=learner.user_id,
        submission_payload={"answer": "x"},
        submission_status="submitted",
        graded_score=None,
    )

    await uow.learning_states.create(
        learner_id=learner.user_id,
        package_id=pkg.package_id,
        current_text_unit_id="tu-1",
        completion_percent=10,
        weak_spots_json=[],
        next_recommended_action="continue",
        last_seen_at=None,
    )
    await uow.search_traces.create(
        retrieval_trace_id="rt-1",
        query_text="shalom",
        scope_json={"package_id": pkg.package_id},
        result_refs_json=[{"ref": pkg.package_id}],
        rerank_model="mock",
        created_by=learner.user_id,
    )

    await uow.commit()
    return {
        "org_id": org.organization_id,
        "learner_id": learner.user_id,
        "pkg_id": pkg.package_id,
        "cohort_id": cohort.cohort_id,
    }


@pytest.mark.asyncio
async def test_uow_commit_rollback_and_reuse(session_factory) -> None:
    async with SQLAlchemyUnitOfWork(session_factory) as uow:
        await uow.organizations.create(
            organization_id="org-rb", name="Rollback Org", slug="org-rb"
        )
        await uow.commit()

    async with SQLAlchemyUnitOfWork(session_factory) as uow:
        org = await uow.organizations.get_by_id("org-rb")
        assert org is not None

    with pytest.raises(RuntimeError):
        async with SQLAlchemyUnitOfWork(session_factory) as uow:
            await uow.organizations.create(
                organization_id="org-fail", name="Fail Org", slug="org-fail"
            )
            raise RuntimeError("force rollback")

    async with SQLAlchemyUnitOfWork(session_factory) as uow:
        org = await uow.organizations.get_by_id("org-fail")
        assert org is None
        await uow.roles.create(
            role_id="role-after-rb", code="after_rb", title="After RB"
        )
        await uow.commit()

    async with SQLAlchemyUnitOfWork(session_factory) as uow:
        role = await uow.roles.get_by_code("after_rb")
        assert role is not None


@pytest.mark.asyncio
async def test_repositories_crud_and_ordering(session_factory) -> None:
    async with SQLAlchemyUnitOfWork(session_factory) as uow:
        ids = await _wait(_seed_core(uow))

    async with SQLAlchemyUnitOfWork(session_factory) as uow:
        # deterministic ordering for text units
        units = await _wait(uow.text_units.get_for_package(ids["pkg_id"]))
        assert [u.unit_order for u in units] == [1, 2]

        # pagination
        items = await _wait(
            uow.courses.get_all_for_org(ids["org_id"], limit=1, offset=0)
        )
        assert len(items) == 1

        # optional FK scenario: review bundle assigned_to is nullable
        bundles = await _wait(
            uow.review_bundles.get_inbox(queue_type="publish_approval", status="open")
        )
        assert bundles and bundles[0].assigned_to is None

        # composite key path
        state = await _wait(
            uow.learning_states.get_state(ids["learner_id"], ids["pkg_id"])
        )
        assert state is not None and state.current_text_unit_id == "tu-1"

        # many-to-many through user_role
        user_roles = await _wait(uow.user_roles.get_for_user(ids["learner_id"]))
        assert len(user_roles) == 1

        # self-reference artifact version
        parent = await _wait(uow.artifact_versions.get_by_id("ver-1"))
        assert parent is not None
        child = await _wait(
            uow.artifact_versions.create(
                version_id="ver-2",
                artifact_type="package",
                artifact_id=ids["pkg_id"],
                parent_version_id=parent.version_id,
                payload_checksum="sha-v2",
                diff_summary="child",
                created_by="user-teacher",
            )
        )
        assert child.parent_version_id == "ver-1"
        await _wait(uow.commit())


@pytest.mark.asyncio
async def test_relationship_eager_loading_and_cascade(session_factory) -> None:
    async with SQLAlchemyUnitOfWork(session_factory) as uow:
        ids = await _seed_core(uow)

    async with SQLAlchemyUnitOfWork(session_factory) as uow:
        stmt = (
            select(ContentPackage)
            .options(
                selectinload(ContentPackage.text_units),
                selectinload(ContentPackage.term_candidates),
                joinedload(ContentPackage.current_version),
            )
            .where(ContentPackage.package_id == ids["pkg_id"])
        )
        pkg = (await uow.session.execute(stmt)).scalar_one()
        assert len(pkg.text_units) == 2
        assert len(pkg.term_candidates) == 1
        assert pkg.current_version is not None

        # delete/cascade through ORM + FK
        deleted = await uow.content_packages.delete(ids["pkg_id"])
        assert deleted is True
        await uow.commit()

    async with SQLAlchemyUnitOfWork(session_factory) as uow:
        pkg = await uow.content_packages.get_by_id(ids["pkg_id"])
        assert pkg is None
        # text units and term candidates should be gone after package deletion
        tu = await uow.text_units.get_by_id("tu-1")
        tc_stmt = select(TermCandidate).where(TermCandidate.term_candidate_id == "tc-1")
        tc = (await uow.session.execute(tc_stmt)).scalar_one_or_none()
        assert tu is None
        assert tc is None


@pytest.mark.asyncio
async def test_assignment_submission_and_trace_paths(session_factory) -> None:
    async with SQLAlchemyUnitOfWork(session_factory) as uow:
        ids = await _seed_core(uow)

    async with SQLAlchemyUnitOfWork(session_factory) as uow:
        assignments = await uow.assignments.get_for_cohort(
            ids["cohort_id"], status="published"
        )
        assert len(assignments) == 1
        subs = await uow.submissions.get_for_assignment("as-1")
        assert len(subs) == 1
        updated = await uow.submissions.update_score(
            "sub-1", score=95.0, feedback="good"
        )
        assert updated is not None and float(updated.graded_score) == 95.0
        traces = await uow.search_traces.get_recent_queries(ids["learner_id"], limit=10)
        assert traces and traces[0].retrieval_trace_id == "rt-1"
        await uow.commit()
