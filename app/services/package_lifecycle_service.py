from __future__ import annotations

from app.dto.workspace import PackageLifecycleSummaryDTO
from app.services.analytics_service import AnalyticsService
from infra.db.session import AsyncSessionFactory
from infra.db.unit_of_work import SQLAlchemyUnitOfWork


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
            latest_decision = None
            if latest_bundle is not None:
                latest_decision_row = await uow.review_decisions.get_latest(
                    latest_bundle.review_bundle_id
                )
                latest_decision = (
                    latest_decision_row.decision
                    if latest_decision_row is not None
                    else None
                )

            assignments = await uow.assignments.get_for_package(
                package_id,
                status="published",
                limit=100,
                offset=0,
            )

        try:
            analytics = await self._analytics_service.get_package_learning_analytics(
                package_id=package_id
            )
            learners_with_state = analytics.learners_with_state
            active_learners = analytics.active_learners
            rejected_progress_updates = analytics.rejected_progress_updates
        except ValueError:
            learners_with_state = 0
            active_learners = 0
            rejected_progress_updates = 0

        teacher_to_reviewer_status = (
            f"Latest review bundle {latest_bundle.review_bundle_id} is {latest_bundle.status}."
            if latest_bundle is not None
            else "No review bundle exists yet for this package."
        )
        reviewer_to_publish_status = (
            "Assignment publish can proceed."
            if package.review_state == "approved"
            and package.current_version_id is not None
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
            latest_assignment_id=(
                assignments[0].assignment_id if assignments else None
            ),
            learners_with_state=learners_with_state,
            active_learners=active_learners,
            rejected_progress_updates=rejected_progress_updates,
            teacher_to_reviewer_status=teacher_to_reviewer_status,
            reviewer_to_publish_status=reviewer_to_publish_status,
            teacher_to_student_status=teacher_to_student_status,
            student_to_teacher_status=student_to_teacher_status,
        )
