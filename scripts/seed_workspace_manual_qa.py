from __future__ import annotations

import asyncio
import json
import sys
from dataclasses import dataclass
from pathlib import Path

from sqlalchemy import delete

sys.path.append(str(Path(__file__).resolve().parents[1]))

from app.config import reload_settings
from app.container import get_container, reset_container
from app.services.learning_state_service import LearningStateService
from infra.db.models.assignment_models import Assignment
from infra.db.models.auth_models import Organization, UserAccount
from infra.db.models.content_models import ContentPackage, SourceDocument, TextUnit
from infra.db.models.course_models import Cohort, Course, Lesson, Module
from infra.db.models.glossary_models import GlossaryEntry, GlossaryScope, TermCandidate
from infra.db.models.learning_models import LearningEvent, LearningState, SRSCard
from infra.db.models.review_models import (
    ArtifactVersion,
    AuditEvent,
    ReviewBundle,
    ReviewDecision,
)
from infra.db.unit_of_work import SQLAlchemyUnitOfWork


@dataclass(frozen=True)
class ManualQAIds:
    organization_id: str = "org-manualqa"
    teacher_id: str = "teacher-manualqa"
    reviewer_id: str = "reviewer-manualqa"
    reviewer_empty_id: str = "reviewer-empty-manualqa"
    learner_id: str = "learner-manualqa"
    course_id: str = "course-manualqa"
    module_id: str = "module-manualqa"
    lesson_id: str = "lesson-manualqa"
    cohort_id: str = "cohort-manualqa"
    source_document_id: str = "doc-manualqa-main"
    glossary_scope_id: str = "scope-manualqa-lesson"
    package_available: str = "pkg-manualqa-available"
    package_draft: str = "pkg-manualqa-draft"
    package_review_blocked: str = "pkg-manualqa-review-blocked"
    package_teacher_blockers: str = "pkg-manualqa-blockers"
    package_ready: str = "pkg-manualqa-ready"
    package_pending_review: str = "pkg-manualqa-pending-review"
    package_stale: str = "pkg-manualqa-stale"
    package_incomplete_audit: str = "pkg-manualqa-incomplete-audit"


IDS = ManualQAIds()


async def purge_manual_qa_entities() -> None:
    session_factory = get_container().session_factory()
    async with SQLAlchemyUnitOfWork(session_factory) as uow:
        for model in (
            AuditEvent,
            ReviewDecision,
            ReviewBundle,
            Assignment,
            SRSCard,
            LearningEvent,
            LearningState,
            ArtifactVersion,
            TextUnit,
            TermCandidate,
            GlossaryEntry,
            GlossaryScope,
            ContentPackage,
            SourceDocument,
            Cohort,
            Lesson,
            Module,
            Course,
            UserAccount,
            Organization,
        ):
            pk_column = next(iter(model.__table__.primary_key.columns))
            await uow.session.execute(delete(model).where(pk_column.like("%manualqa%")))
        await uow.commit()


async def seed_manual_qa_entities() -> dict[str, str]:
    session_factory = get_container().session_factory()
    learning_service: LearningStateService = get_container().learning_state_service()

    await purge_manual_qa_entities()

    async with SQLAlchemyUnitOfWork(session_factory) as uow:
        await uow.organizations.create(
            organization_id=IDS.organization_id,
            name="Manual QA Org",
            slug="manual-qa-org",
        )
        await uow.users.create(
            user_id=IDS.teacher_id,
            organization_id=IDS.organization_id,
            email="teacher-manualqa@example.com",
            display_name="Teacher Manual QA",
            locale="ru",
            is_active=True,
        )
        await uow.users.create(
            user_id=IDS.reviewer_id,
            organization_id=IDS.organization_id,
            email="reviewer-manualqa@example.com",
            display_name="Reviewer Manual QA",
            locale="ru",
            is_active=True,
        )
        await uow.users.create(
            user_id=IDS.reviewer_empty_id,
            organization_id=IDS.organization_id,
            email="reviewer-empty-manualqa@example.com",
            display_name="Reviewer Empty Manual QA",
            locale="ru",
            is_active=True,
        )
        await uow.users.create(
            user_id=IDS.learner_id,
            organization_id=IDS.organization_id,
            email="learner-manualqa@example.com",
            display_name="Learner Manual QA",
            locale="ru",
            is_active=True,
        )
        await uow.courses.create(
            course_id=IDS.course_id,
            organization_id=IDS.organization_id,
            title="Manual QA Course",
            description="Deterministic manual QA seed course",
            owner_user_id=IDS.teacher_id,
            status="active",
        )
        await uow.modules.create(
            module_id=IDS.module_id,
            course_id=IDS.course_id,
            title="Manual QA Module",
            order_index=1,
            target_levels=["A1"],
            target_skills=["reading"],
            status="active",
        )
        await uow.lessons.create(
            lesson_id=IDS.lesson_id,
            module_id=IDS.module_id,
            title="Manual QA Lesson",
            lesson_type="reading",
            source_mode="document_import",
            publication_status="draft",
            current_version_id=None,
        )
        await uow.cohorts.create(
            cohort_id=IDS.cohort_id,
            course_id=IDS.course_id,
            title="Manual QA Cohort",
            status="active",
        )
        await uow.source_documents.create(
            document_id=IDS.source_document_id,
            organization_id=IDS.organization_id,
            source_type="pdf",
            title="Manual QA Source Document",
            language_mix="he-ru",
            checksum_sha256="sha-manualqa-source",
            storage_uri="file:///manualqa/source.pdf",
            ingestion_status="parsed",
            parse_confidence=0.98,
            created_by=IDS.teacher_id,
        )
        await uow.glossary_scopes.create(
            scope_id=IDS.glossary_scope_id,
            scope_type="lesson",
            owner_ref_id=IDS.lesson_id,
            created_by=IDS.teacher_id,
        )

        for package_id in (
            IDS.package_available,
            IDS.package_draft,
            IDS.package_review_blocked,
            IDS.package_teacher_blockers,
            IDS.package_ready,
            IDS.package_pending_review,
            IDS.package_stale,
            IDS.package_incomplete_audit,
        ):
            await uow.content_packages.create(
                package_id=package_id,
                lesson_id=IDS.lesson_id,
                source_document_id=IDS.source_document_id,
                package_kind="reading",
                target_level="A1",
                domain_tag=None,
                status="parsed",
                review_state="pending",
                current_version_id=None,
                created_by=IDS.teacher_id,
            )

        await uow.term_candidates.upsert(
            term_candidate_id="tc-manualqa-blocker",
            package_id=IDS.package_teacher_blockers,
            source_term_he="מורה",
            normalized_term_he="מורה",
            candidate_translation_ru="учитель",
            confidence=0.77,
            candidate_status="pending",
        )
        await uow.glossary_entries.create(
            glossary_entry_id="ge-manualqa-approved",
            scope_id=IDS.glossary_scope_id,
            source_term_he="שלום",
            normalized_term_he="שלום",
            target_term_ru="привет",
            explanation_ru="approved seed entry",
            domain_tag=None,
            status="approved",
            provenance="manualqa_seed",
            owner_user_id=IDS.teacher_id,
        )

        version_ids = {
            IDS.package_available: "ver-manualqa-available-v1",
            IDS.package_review_blocked: "ver-manualqa-review-blocked-v1",
            IDS.package_ready: "ver-manualqa-ready-v1",
            IDS.package_pending_review: "ver-manualqa-pending-review-v1",
            IDS.package_stale: "ver-manualqa-stale-v1",
            IDS.package_incomplete_audit: "ver-manualqa-incomplete-audit-v1",
        }
        for package_id, version_id in version_ids.items():
            await uow.artifact_versions.create(
                version_id=version_id,
                artifact_type="package",
                artifact_id=package_id,
                parent_version_id=None,
                payload_checksum=f"sha-{version_id}",
                diff_summary=f"Seed snapshot for {package_id}",
                created_by=IDS.teacher_id,
            )
            await uow.content_packages.update(
                package_id,
                status="published",
                review_state="pending",
                current_version_id=version_id,
            )
            await uow.text_units.upsert(
                text_unit_id=f"unit-{package_id}",
                package_id=package_id,
                segment_id=None,
                unit_order=1,
                source_text_he="שלום עולם",
                adapted_text_he="שלום עולם",
                aligned_text_ru="Привет, мир",
                text_level="A1",
                readability_score=1.0,
            )

        await uow.commit()

    await seed_review_and_publish_states()
    await learning_service.update_progress(
        package_id=IDS.package_available,
        learner_id=IDS.learner_id,
        completion_percent=72,
        current_text_unit_id=f"unit-{IDS.package_available}",
        next_recommended_action="practice",
    )

    return {
        "student_home": f"/workspace/student/{IDS.learner_id}",
        "student_available": f"/workspace/student/{IDS.learner_id}/readings/{IDS.package_available}",
        "student_not_published": f"/workspace/student/{IDS.learner_id}/readings/{IDS.package_draft}",
        "student_review_blocked": f"/workspace/student/{IDS.learner_id}/readings/{IDS.package_review_blocked}",
        "teacher_home": f"/workspace/teacher/{IDS.teacher_id}",
        "teacher_blockers": f"/workspace/teacher/{IDS.teacher_id}/packages/{IDS.package_teacher_blockers}",
        "teacher_ready": f"/workspace/teacher/{IDS.teacher_id}/packages/{IDS.package_ready}",
        "reviewer_home": f"/workspace/reviewer/{IDS.reviewer_id}",
        "reviewer_empty_home": f"/workspace/reviewer/{IDS.reviewer_empty_id}",
        "reviewer_pending": f"/workspace/reviewer/{IDS.reviewer_id}/bundles/rb-manualqa-pending-review",
        "reviewer_stale": f"/workspace/reviewer/{IDS.reviewer_id}/bundles/rb-manualqa-stale",
        "reviewer_incomplete_audit": f"/workspace/reviewer/{IDS.reviewer_id}/bundles/rb-manualqa-incomplete-audit",
    }


async def seed_review_and_publish_states() -> None:
    session_factory = get_container().session_factory()
    async with SQLAlchemyUnitOfWork(session_factory) as uow:
        await uow.review_bundles.create(
            review_bundle_id="rb-manualqa-available",
            artifact_type="package",
            artifact_id=IDS.package_available,
            queue_type="publish_approval",
            status="approved",
            severity="normal",
            assigned_to=IDS.reviewer_id,
            created_by=IDS.teacher_id,
        )
        await uow.review_decisions.create(
            decision_id="rd-manualqa-available",
            review_bundle_id="rb-manualqa-available",
            reviewer_id=IDS.reviewer_id,
            decision="approved",
            comment="Seed available package",
        )
        await uow.audit.log(
            actor_user_id=IDS.teacher_id,
            event_type="review_bundle_created",
            artifact_type="package",
            artifact_id=IDS.package_available,
            payload={
                "bundle_id": "rb-manualqa-available",
                "queue_type": "publish_approval",
                "version_id": "ver-manualqa-available-v1",
                "recorded_at": "2026-04-12T10:00:00+00:00",
            },
        )
        await uow.audit.log(
            actor_user_id=IDS.reviewer_id,
            event_type="review_decision_submitted",
            artifact_type="package",
            artifact_id=IDS.package_available,
            payload={
                "bundle_id": "rb-manualqa-available",
                "decision": "approved",
                "reviewer_id": IDS.reviewer_id,
                "recorded_at": "2026-04-12T10:05:00+00:00",
            },
        )
        await uow.content_packages.update(
            IDS.package_available,
            review_state="approved",
        )
        await uow.assignments.create(
            assignment_id="as-manualqa-available",
            package_id=IDS.package_available,
            package_version_id="ver-manualqa-available-v1",
            cohort_id=IDS.cohort_id,
            title="Manual QA Available Assignment",
            due_at=None,
            visibility_mode="cohort",
            status="published",
            grading_mode="hybrid",
            created_by=IDS.teacher_id,
        )
        await uow.audit.log(
            actor_user_id=IDS.teacher_id,
            event_type="assignment_published",
            artifact_type="assignment",
            artifact_id="as-manualqa-available",
            payload={
                "cohort_id": IDS.cohort_id,
                "package_id": IDS.package_available,
                "package_version_id": "ver-manualqa-available-v1",
                "recorded_at": "2026-04-12T10:10:00+00:00",
            },
        )

        await uow.review_bundles.create(
            review_bundle_id="rb-manualqa-review-blocked",
            artifact_type="package",
            artifact_id=IDS.package_review_blocked,
            queue_type="publish_approval",
            status="changes_requested",
            severity="normal",
            assigned_to=IDS.reviewer_id,
            created_by=IDS.teacher_id,
        )
        await uow.review_decisions.create(
            decision_id="rd-manualqa-review-blocked",
            review_bundle_id="rb-manualqa-review-blocked",
            reviewer_id=IDS.reviewer_id,
            decision="changes_requested",
            comment="Seed blocked package",
        )
        await uow.audit.log(
            actor_user_id=IDS.teacher_id,
            event_type="review_bundle_created",
            artifact_type="package",
            artifact_id=IDS.package_review_blocked,
            payload={
                "bundle_id": "rb-manualqa-review-blocked",
                "queue_type": "publish_approval",
                "version_id": "ver-manualqa-review-blocked-v1",
                "recorded_at": "2026-04-12T10:15:00+00:00",
            },
        )
        await uow.audit.log(
            actor_user_id=IDS.reviewer_id,
            event_type="review_decision_submitted",
            artifact_type="package",
            artifact_id=IDS.package_review_blocked,
            payload={
                "bundle_id": "rb-manualqa-review-blocked",
                "decision": "changes_requested",
                "reviewer_id": IDS.reviewer_id,
                "recorded_at": "2026-04-12T10:20:00+00:00",
            },
        )
        await uow.content_packages.update(
            IDS.package_review_blocked,
            review_state="changes_requested",
        )

        await uow.review_bundles.create(
            review_bundle_id="rb-manualqa-ready",
            artifact_type="package",
            artifact_id=IDS.package_ready,
            queue_type="publish_approval",
            status="approved",
            severity="normal",
            assigned_to=IDS.reviewer_id,
            created_by=IDS.teacher_id,
        )
        await uow.review_decisions.create(
            decision_id="rd-manualqa-ready",
            review_bundle_id="rb-manualqa-ready",
            reviewer_id=IDS.reviewer_id,
            decision="approved",
            comment="Seed ready package",
        )
        await uow.audit.log(
            actor_user_id=IDS.teacher_id,
            event_type="review_bundle_created",
            artifact_type="package",
            artifact_id=IDS.package_ready,
            payload={
                "bundle_id": "rb-manualqa-ready",
                "queue_type": "publish_approval",
                "version_id": "ver-manualqa-ready-v1",
                "recorded_at": "2026-04-12T10:25:00+00:00",
            },
        )
        await uow.audit.log(
            actor_user_id=IDS.reviewer_id,
            event_type="review_decision_submitted",
            artifact_type="package",
            artifact_id=IDS.package_ready,
            payload={
                "bundle_id": "rb-manualqa-ready",
                "decision": "approved",
                "reviewer_id": IDS.reviewer_id,
                "recorded_at": "2026-04-12T10:30:00+00:00",
            },
        )
        await uow.content_packages.update(
            IDS.package_ready,
            review_state="approved",
        )

        await uow.review_bundles.create(
            review_bundle_id="rb-manualqa-pending-review",
            artifact_type="package",
            artifact_id=IDS.package_pending_review,
            queue_type="publish_approval",
            status="open",
            severity="normal",
            assigned_to=IDS.reviewer_id,
            created_by=IDS.teacher_id,
        )
        await uow.audit.log(
            actor_user_id=IDS.teacher_id,
            event_type="review_bundle_created",
            artifact_type="package",
            artifact_id=IDS.package_pending_review,
            payload={
                "bundle_id": "rb-manualqa-pending-review",
                "queue_type": "publish_approval",
                "version_id": "ver-manualqa-pending-review-v1",
                "recorded_at": "2026-04-12T10:35:00+00:00",
            },
        )

        await uow.review_bundles.create(
            review_bundle_id="rb-manualqa-stale",
            artifact_type="package",
            artifact_id=IDS.package_stale,
            queue_type="publish_approval",
            status="approved",
            severity="normal",
            assigned_to=IDS.reviewer_id,
            created_by=IDS.teacher_id,
        )
        await uow.review_decisions.create(
            decision_id="rd-manualqa-stale",
            review_bundle_id="rb-manualqa-stale",
            reviewer_id=IDS.reviewer_id,
            decision="approved",
            comment="Seed stale relation",
        )
        await uow.audit.log(
            actor_user_id=IDS.teacher_id,
            event_type="review_bundle_created",
            artifact_type="package",
            artifact_id=IDS.package_stale,
            payload={
                "bundle_id": "rb-manualqa-stale",
                "queue_type": "publish_approval",
                "version_id": "ver-manualqa-stale-v1",
                "recorded_at": "2026-04-12T10:40:00+00:00",
            },
        )
        await uow.audit.log(
            actor_user_id=IDS.reviewer_id,
            event_type="review_decision_submitted",
            artifact_type="package",
            artifact_id=IDS.package_stale,
            payload={
                "bundle_id": "rb-manualqa-stale",
                "decision": "approved",
                "reviewer_id": IDS.reviewer_id,
                "recorded_at": "2026-04-12T10:45:00+00:00",
            },
        )
        await uow.artifact_versions.create(
            version_id="ver-manualqa-stale-v2",
            artifact_type="package",
            artifact_id=IDS.package_stale,
            parent_version_id="ver-manualqa-stale-v1",
            payload_checksum="sha-ver-manualqa-stale-v2",
            diff_summary="Stale follow-up version",
            created_by=IDS.teacher_id,
        )
        await uow.content_packages.update(
            IDS.package_stale,
            review_state="approved",
            current_version_id="ver-manualqa-stale-v2",
        )

        await uow.review_bundles.create(
            review_bundle_id="rb-manualqa-incomplete-audit",
            artifact_type="package",
            artifact_id=IDS.package_incomplete_audit,
            queue_type="publish_approval",
            status="approved",
            severity="normal",
            assigned_to=IDS.reviewer_id,
            created_by=IDS.teacher_id,
        )
        await uow.review_decisions.create(
            decision_id="rd-manualqa-incomplete-audit",
            review_bundle_id="rb-manualqa-incomplete-audit",
            reviewer_id=IDS.reviewer_id,
            decision="approved",
            comment="Incomplete audit payload seed",
        )
        await uow.content_packages.update(
            IDS.package_incomplete_audit,
            review_state="approved",
        )

        await uow.commit()


async def main() -> None:
    reload_settings()
    reset_container()
    try:
        routes = await seed_manual_qa_entities()
        print(
            json.dumps(
                {"status": "seeded", "routes": routes}, ensure_ascii=False, indent=2
            )
        )
    finally:
        await get_container().engine().dispose()
        reset_container()


if __name__ == "__main__":
    asyncio.run(main())
