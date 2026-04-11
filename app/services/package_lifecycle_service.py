from __future__ import annotations

import logging

from app.dto.workspace import (
    ConfidenceMarkerDTO,
    PackageLifecycleSummaryDTO,
    ProvenanceCardDTO,
    RoleHandoffDTO,
)
from app.services.analytics_service import AnalyticsService
from infra.db.session import AsyncSessionFactory
from infra.db.unit_of_work import SQLAlchemyUnitOfWork


logger = logging.getLogger("app.workspace.lifecycle")


class PackageLifecycleService:
    def __init__(
        self,
        *,
        session_factory: AsyncSessionFactory,
        analytics_service: AnalyticsService,
    ) -> None:
        self._session_factory = session_factory
        self._analytics_service = analytics_service

    async def get_summary(self, *, package_id: str) -> PackageLifecycleSummaryDTO:
        async with SQLAlchemyUnitOfWork(self._session_factory) as uow:
            package = await uow.content_packages.get_by_id(package_id)
            if package is None:
                raise LookupError(f"Package {package_id} not found.")

            review_bundles = await uow.review_bundles.get_for_artifact(
                artifact_type="package",
                artifact_id=package_id,
                limit=20,
            )
            latest_bundle = review_bundles[0] if review_bundles else None
            latest_decision_row = None
            if latest_bundle is not None:
                latest_decision_row = await uow.review_decisions.get_latest(
                    latest_bundle.review_bundle_id
                )

            assignments = await uow.assignments.get_for_package(
                package_id,
                status="published",
                limit=100,
                offset=0,
            )
            source_document = None
            if package.source_document_id is not None:
                source_document = await uow.source_documents.get_by_id(
                    package.source_document_id
                )

            audit_rows = await uow.audit.get_for_artifact(
                artifact_type="package",
                artifact_id=package_id,
                limit=100,
                offset=0,
            )

            created_bundle_payload = self._find_audit_payload(
                audit_rows=audit_rows,
                event_type="review_bundle_created",
                bundle_id=(
                    latest_bundle.review_bundle_id
                    if latest_bundle is not None
                    else None
                ),
            )
            decision_payload = self._find_audit_payload(
                audit_rows=audit_rows,
                event_type="review_decision_submitted",
                bundle_id=(
                    latest_bundle.review_bundle_id
                    if latest_bundle is not None
                    else None
                ),
            )
        try:
            analytics = await self._analytics_service.get_package_learning_analytics(
                package_id=package_id
            )
            learners_with_state = analytics.learners_with_state
            active_learners = analytics.active_learners
            rejected_progress_updates = analytics.rejected_progress_updates
            uptake_summary = await self._analytics_service.get_teacher_uptake_summary(
                package_id=package_id
            )
        except ValueError:
            learners_with_state = 0
            active_learners = 0
            rejected_progress_updates = 0
            uptake_summary = {
                "active_learners": 0,
                "learners_with_state": 0,
                "rejected_progress_updates": 0,
                "dominant_next_action": "continue_reading",
            }

        reviewed_version_id = (
            created_bundle_payload.get("version_id")
            if created_bundle_payload is not None
            else None
        )
        latest_decision = (
            latest_decision_row.decision if latest_decision_row is not None else None
        )
        latest_decision_at = (
            decision_payload.get("recorded_at")
            if decision_payload is not None
            else None
        )
        latest_decision_actor = (
            decision_payload.get("reviewer_id")
            if decision_payload is not None
            else (
                latest_decision_row.reviewer_id
                if latest_decision_row is not None
                else None
            )
        )

        stale_dependencies: list[str] = []
        operational_warnings: list[str] = []
        freshness_state = "fresh"

        if package.current_version_id is None:
            stale_dependencies.append("current_version_missing")
        if reviewed_version_id and package.current_version_id:
            if reviewed_version_id != package.current_version_id:
                stale_dependencies.append("review_is_lagging_current_version")
        if latest_bundle is not None and latest_bundle.status == "open":
            freshness_state = "review_pending"
        if rejected_progress_updates > 0:
            operational_warnings.append("learner_progress_rejections_present")
        if source_document is not None and source_document.ingestion_status != "parsed":
            operational_warnings.append("source_document_ingestion_not_final")
        if (
            latest_decision is not None
            and latest_decision_at is None
            and latest_decision_actor is not None
        ):
            operational_warnings.append("decision_audit_timestamp_missing")
        if stale_dependencies:
            freshness_state = "stale"
            operational_warnings.extend(stale_dependencies)

        trust_blockers: list[str] = []
        if package.review_state != "approved":
            trust_blockers.append("review_gate_not_approved")
        if package.current_version_id is None:
            trust_blockers.append("current_version_missing")
        if stale_dependencies:
            trust_blockers.extend(stale_dependencies)
        if latest_decision is not None and latest_decision_at is None:
            trust_blockers.append("decision_audit_incomplete")
        if source_document is not None and source_document.ingestion_status != "parsed":
            trust_blockers.append("source_ingestion_not_ready")

        publish_readiness = (
            "ready_for_assignment_publish"
            if package.review_state == "approved"
            and package.current_version_id is not None
            else "blocked"
        )
        assignment_reach_snapshot = (
            f"{len(assignments)} published assignment(s) currently expose this package."
            if assignments
            else "No published assignments expose this package yet."
        )
        learner_activity_snapshot = (
            f"{uptake_summary['active_learners']} active learner(s), {uptake_summary['learners_with_state']} learner state snapshot(s), {uptake_summary['rejected_progress_updates']} rejected progress update(s)."
            if learners_with_state > 0 or rejected_progress_updates > 0
            else "No learner activity has been recorded for this package yet."
        )
        feedback_loop_status = (
            f"Teacher can already inspect learner uptake; dominant next action is {uptake_summary['dominant_next_action']}."
            if learners_with_state > 0
            else "Teacher feedback loop has not started yet because no learner state exists."
        )

        teacher_to_reviewer_status = (
            f"Latest review bundle {latest_bundle.review_bundle_id} is {latest_bundle.status}."
            if latest_bundle is not None
            else "No review bundle exists yet for this package."
        )
        reviewer_to_publish_status = (
            "Assignment publish can proceed."
            if publish_readiness == "ready_for_assignment_publish"
            else "Publish remains blocked until review approval and current version are present."
        )
        teacher_to_student_status = (
            f"Learner-visible now via {len(assignments)} published assignment(s)."
            if package.status == "published"
            else "Not learner-visible yet because the package is not published."
        )
        student_to_teacher_status = (
            f"{active_learners} active learner(s), {learners_with_state} learner state snapshot(s), {rejected_progress_updates} rejected progress update(s)."
            if learners_with_state > 0 or rejected_progress_updates > 0
            else "No learner progress has reached teacher-level visibility yet."
        )
        low_trust_reason = (
            "; ".join(trust_blockers)
            if trust_blockers
            else "Operational trust baseline is aligned for the current package."
        )

        role_handoffs = [
            RoleHandoffDTO(
                label="Teacher → Reviewer",
                state=("ready" if latest_bundle is not None else "blocked"),
                detail=teacher_to_reviewer_status,
                next_action=(
                    "inspect_review_bundle"
                    if latest_bundle is not None
                    else "create_review_bundle"
                ),
                is_blocker=latest_bundle is None,
            ),
            RoleHandoffDTO(
                label="Reviewer → Publish",
                state="ready"
                if publish_readiness == "ready_for_assignment_publish"
                else "blocked",
                detail=reviewer_to_publish_status,
                next_action=(
                    "publish_assignment"
                    if publish_readiness == "ready_for_assignment_publish"
                    else "clear_governance_blockers"
                ),
                is_blocker=publish_readiness != "ready_for_assignment_publish",
            ),
            RoleHandoffDTO(
                label="Teacher → Student",
                state="visible" if package.status == "published" else "blocked",
                detail=teacher_to_student_status,
                next_action=(
                    "monitor_student_visibility"
                    if package.status == "published"
                    else "publish_package"
                ),
                is_blocker=package.status != "published",
            ),
            RoleHandoffDTO(
                label="Student → Teacher",
                state="active" if learners_with_state > 0 else "waiting",
                detail=student_to_teacher_status,
                next_action=(
                    "inspect_uptake"
                    if learners_with_state > 0
                    else "wait_for_first_progress"
                ),
                is_blocker=False,
            ),
        ]

        provenance_cards = self._build_provenance_cards(
            package_id=package.package_id,
            package_status=package.status,
            review_bundle_id=(
                latest_bundle.review_bundle_id if latest_bundle is not None else None
            ),
            reviewed_version_id=reviewed_version_id,
            source_document_id=package.source_document_id,
            latest_decision=latest_decision,
            latest_assignment_id=assignments[0].assignment_id if assignments else None,
            audit_event_ids=[row.audit_event_id for row in audit_rows[:3]],
            stale_dependencies=stale_dependencies,
        )
        confidence_markers = self._build_confidence_markers(
            package_status=package.status,
            review_state=package.review_state,
            publish_readiness=publish_readiness,
            glossary_ready=source_document is None
            or source_document.ingestion_status == "parsed",
            freshness_state=freshness_state,
            audit_complete=latest_decision is None or latest_decision_at is not None,
        )

        logger.info(
            "Built package lifecycle summary",
            extra={
                "package_id": package.package_id,
                "review_bundle_id": (
                    latest_bundle.review_bundle_id
                    if latest_bundle is not None
                    else None
                ),
                "publish_readiness": publish_readiness,
                "freshness_state": freshness_state,
                "stale_dependencies": stale_dependencies,
            },
        )

        return PackageLifecycleSummaryDTO(
            package_id=package.package_id,
            package_status=package.status,
            review_state=package.review_state,
            current_version_id=package.current_version_id,
            latest_review_bundle_id=(
                latest_bundle.review_bundle_id if latest_bundle is not None else None
            ),
            latest_review_bundle_status=(
                latest_bundle.status if latest_bundle is not None else None
            ),
            latest_review_assigned_to=(
                latest_bundle.assigned_to if latest_bundle is not None else None
            ),
            latest_review_decision=latest_decision,
            published_assignments_count=len(assignments),
            latest_assignment_id=assignments[0].assignment_id if assignments else None,
            learners_with_state=learners_with_state,
            active_learners=active_learners,
            rejected_progress_updates=rejected_progress_updates,
            teacher_to_reviewer_status=teacher_to_reviewer_status,
            reviewer_to_publish_status=reviewer_to_publish_status,
            teacher_to_student_status=teacher_to_student_status,
            student_to_teacher_status=student_to_teacher_status,
            role_handoffs=role_handoffs,
            last_reviewed_version=reviewed_version_id,
            latest_decision_at=latest_decision_at,
            latest_decision_actor=latest_decision_actor,
            artifact_version_ref=package.current_version_id,
            source_document_ref=package.source_document_id,
            review_decision_ref=latest_decision,
            audit_event_refs=[row.audit_event_id for row in audit_rows[:5]],
            publish_readiness=publish_readiness,
            assignment_reach_snapshot=assignment_reach_snapshot,
            learner_activity_snapshot=learner_activity_snapshot,
            feedback_loop_status=feedback_loop_status,
            operational_warnings=operational_warnings,
            freshness_state=freshness_state,
            stale_dependencies=stale_dependencies,
            low_trust_reason=low_trust_reason,
            trust_blockers=trust_blockers,
            provenance_cards=provenance_cards,
            confidence_markers=confidence_markers,
        )

    @staticmethod
    def _find_audit_payload(
        *,
        audit_rows: list,
        event_type: str,
        bundle_id: str | None = None,
        artifact_id: str | None = None,
    ) -> dict | None:
        for row in audit_rows:
            if row.event_type != event_type:
                continue
            payload = row.event_payload or {}
            if bundle_id is not None and payload.get("bundle_id") != bundle_id:
                continue
            if artifact_id is not None and row.artifact_id != artifact_id:
                continue
            return payload
        return None

    @staticmethod
    def _build_provenance_cards(
        *,
        package_id: str,
        package_status: str,
        review_bundle_id: str | None,
        reviewed_version_id: str | None,
        source_document_id: str | None,
        latest_decision: str | None,
        latest_assignment_id: str | None,
        audit_event_ids: list[str],
        stale_dependencies: list[str],
    ) -> list[ProvenanceCardDTO]:
        cards = [
            ProvenanceCardDTO(
                title="Current package source",
                status="manual" if source_document_id is not None else "derived",
                detail=(
                    f"Package {package_id} originates from source document {source_document_id}."
                    if source_document_id is not None
                    else "Package has no linked source document reference."
                ),
                reference_id=source_document_id,
                reference_kind="source_document",
                derived_vs_manual="manual"
                if source_document_id is not None
                else "derived",
                action_hint="Keep source-document lineage visible in teacher and reviewer flows.",
            ),
            ProvenanceCardDTO(
                title="Review lineage",
                status="reviewed" if latest_decision is not None else "unreviewed",
                detail=(
                    f"Latest review bundle {review_bundle_id} resolved with decision {latest_decision}."
                    if latest_decision is not None and review_bundle_id is not None
                    else "No resolved review decision is attached to this package yet."
                ),
                reference_id=review_bundle_id,
                reference_kind="review_bundle",
                derived_vs_manual="derived",
                action_hint="Reviewer surface should expose bundle context before publish consequences.",
            ),
            ProvenanceCardDTO(
                title="Version reference",
                status="fresh" if not stale_dependencies else "stale",
                detail=(
                    f"Latest reviewed version {reviewed_version_id} still matches the current package version."
                    if reviewed_version_id is not None and not stale_dependencies
                    else "Reviewed version context is missing or lagging behind the current package version."
                ),
                reference_id=reviewed_version_id,
                reference_kind="artifact_version",
                derived_vs_manual="derived",
                action_hint="Teacher must refresh review context when current version changes.",
            ),
            ProvenanceCardDTO(
                title="Publish exposure",
                status="published"
                if package_status == "published"
                else "not_published",
                detail=(
                    f"Latest learner-visible assignment is {latest_assignment_id}."
                    if latest_assignment_id is not None
                    else "No learner-visible assignment exists yet."
                ),
                reference_id=latest_assignment_id,
                reference_kind="assignment",
                derived_vs_manual="derived",
                action_hint="Student visibility must remain tied to explicit publish and assignment state.",
            ),
        ]
        if audit_event_ids:
            cards.append(
                ProvenanceCardDTO(
                    title="Audit evidence",
                    status="traceable",
                    detail="Recent audit evidence is available for the current package lifecycle.",
                    reference_id=", ".join(audit_event_ids),
                    reference_kind="audit_events",
                    derived_vs_manual="derived",
                    action_hint="Use audit references to diagnose governance drift before deeper premium panels.",
                )
            )
        return cards

    @staticmethod
    def _build_confidence_markers(
        *,
        package_status: str,
        review_state: str,
        publish_readiness: str,
        glossary_ready: bool,
        freshness_state: str,
        audit_complete: bool,
    ) -> list[ConfidenceMarkerDTO]:
        return [
            ConfidenceMarkerDTO(
                label="Package visibility",
                state="trusted" if package_status == "published" else "blocked",
                detail=(
                    "Learner-facing visibility is active."
                    if package_status == "published"
                    else "Learner-facing visibility is blocked until explicit publish."
                ),
                reference_id=package_status,
                low_trust_reason=(
                    "Package is not yet learner-visible."
                    if package_status != "published"
                    else None
                ),
                trust_blockers=(
                    ["package_not_published"] if package_status != "published" else []
                ),
                is_blocker=package_status != "published",
            ),
            ConfidenceMarkerDTO(
                label="Review gate",
                state="trusted" if review_state == "approved" else "blocked",
                detail=(
                    "Latest review gate is approved."
                    if review_state == "approved"
                    else f"Current review state is {review_state}."
                ),
                reference_id=review_state,
                low_trust_reason=(
                    f"Review state is {review_state}."
                    if review_state != "approved"
                    else None
                ),
                trust_blockers=(
                    [f"review_state:{review_state}"]
                    if review_state != "approved"
                    else []
                ),
                is_blocker=review_state != "approved",
            ),
            ConfidenceMarkerDTO(
                label="Publish readiness",
                state="trusted"
                if publish_readiness == "ready_for_assignment_publish"
                else "blocked",
                detail=(
                    "Assignments can be published without violating current governance rules."
                    if publish_readiness == "ready_for_assignment_publish"
                    else "Assignments remain blocked until review approval and current version are present."
                ),
                reference_id=publish_readiness,
                low_trust_reason=(
                    "Assignment publish is still blocked."
                    if publish_readiness != "ready_for_assignment_publish"
                    else None
                ),
                trust_blockers=(
                    ["assignment_publish_blocked"]
                    if publish_readiness != "ready_for_assignment_publish"
                    else []
                ),
                is_blocker=publish_readiness != "ready_for_assignment_publish",
            ),
            ConfidenceMarkerDTO(
                label="Glossary and source readiness",
                state="trusted" if glossary_ready else "warning",
                detail=(
                    "Source ingestion baseline is ready for the current shells."
                    if glossary_ready
                    else "Source ingestion is not yet in a parsed-ready state."
                ),
                reference_id="source_ingestion",
                low_trust_reason=(
                    "Source ingestion is not yet final." if not glossary_ready else None
                ),
                trust_blockers=(
                    ["source_ingestion_not_ready"] if not glossary_ready else []
                ),
                is_blocker=not glossary_ready,
            ),
            ConfidenceMarkerDTO(
                label="Freshness",
                state="trusted" if freshness_state == "fresh" else "warning",
                detail=(
                    "Operational dependencies are fresh."
                    if freshness_state == "fresh"
                    else f"Operational freshness state is {freshness_state}."
                ),
                reference_id=freshness_state,
                low_trust_reason=(
                    f"Freshness state is {freshness_state}."
                    if freshness_state != "fresh"
                    else None
                ),
                trust_blockers=(
                    [f"freshness:{freshness_state}"]
                    if freshness_state != "fresh"
                    else []
                ),
                is_blocker=freshness_state == "stale",
            ),
            ConfidenceMarkerDTO(
                label="Audit completeness",
                state="trusted" if audit_complete else "warning",
                detail=(
                    "Recent governance decisions have usable audit evidence."
                    if audit_complete
                    else "Governance context exists, but audit evidence is incomplete."
                ),
                reference_id="audit",
                low_trust_reason=(
                    "Audit evidence is incomplete." if not audit_complete else None
                ),
                trust_blockers=(["audit_incomplete"] if not audit_complete else []),
                is_blocker=not audit_complete,
            ),
        ]
