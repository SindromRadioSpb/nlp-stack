from __future__ import annotations

from app.dto.review import ReviewBundleDTO
from app.dto.workspace import (
    ConfidenceMarkerDTO,
    ProvenanceCardDTO,
    ReviewerBundleCardDTO,
    ReviewerBundleWorkspaceDTO,
    ReviewerWorkspaceHomeDTO,
    SurfaceStateDTO,
)
from app.services.package_lifecycle_service import PackageLifecycleService
from app.services.review_service import ReviewService
from infra.db.session import AsyncSessionFactory
from infra.db.unit_of_work import SQLAlchemyUnitOfWork


class ReviewerWorkspaceService:
    def __init__(
        self,
        *,
        session_factory: AsyncSessionFactory,
        review_service: ReviewService,
        package_lifecycle_service: PackageLifecycleService,
    ) -> None:
        self._session_factory = session_factory
        self._review_service = review_service
        self._package_lifecycle_service = package_lifecycle_service

    async def get_home(self, *, reviewer_id: str) -> ReviewerWorkspaceHomeDTO:
        async with SQLAlchemyUnitOfWork(self._session_factory) as uow:
            bundles = await uow.review_bundles.get_assigned_to(
                reviewer_id,
                status="open",
            )
            latest_decisions = {
                bundle.review_bundle_id: await uow.review_decisions.get_latest(
                    bundle.review_bundle_id
                )
                for bundle in bundles
            }

        if not bundles:
            return ReviewerWorkspaceHomeDTO(
                reviewer_id=reviewer_id,
                assigned_bundles=[],
                empty_state_title="No review bundles are assigned",
                empty_state_detail=(
                    "The governance inbox becomes active when open review bundles are assigned to this reviewer."
                ),
            )

        return ReviewerWorkspaceHomeDTO(
            reviewer_id=reviewer_id,
            assigned_bundles=[
                ReviewerBundleCardDTO(
                    bundle=ReviewBundleDTO.model_validate(bundle.to_dict()),
                    entry_label="Open governance shell",
                    latest_decision=(
                        latest_decisions[bundle.review_bundle_id].decision
                        if latest_decisions[bundle.review_bundle_id] is not None
                        else None
                    ),
                )
                for bundle in bundles
            ],
        )

    async def get_bundle_workspace(
        self,
        *,
        reviewer_id: str,
        bundle_id: str,
    ) -> ReviewerBundleWorkspaceDTO:
        context = await self._review_service.get_bundle_context(bundle_id=bundle_id)
        bundle = context.bundle
        if bundle.assigned_to is not None and bundle.assigned_to != reviewer_id:
            raise PermissionError(
                "Only the assigned reviewer can open this governance shell."
            )
        lifecycle_summary = await self._package_lifecycle_service.get_summary(
            package_id=bundle.artifact_id
        )
        publish_handoff = next(
            (
                handoff
                for handoff in lifecycle_summary.role_handoffs
                if handoff.label == "Reviewer → Publish"
            ),
            None,
        )
        review_block_reason = None
        if not all(context.decision_preconditions.values()):
            review_block_reason = "Decision preconditions are incomplete; governance action must stay explicit."

        surface_state = SurfaceStateDTO(
            availability_state="available",
            availability_reason="assigned_reviewer_context",
            loading_hint="Reviewer shell keeps lineage, decision preconditions and audit evidence visible before action.",
            review_block_reason=review_block_reason,
            publish_blockers=(
                []
                if lifecycle_summary.publish_readiness == "ready_for_assignment_publish"
                else [
                    "Package cannot move to assignment publish until governance blockers clear."
                ]
            ),
            stale_flags=lifecycle_summary.stale_dependencies,
            next_meaningful_action=(
                publish_handoff.next_action
                if publish_handoff is not None and publish_handoff.is_blocker
                else (
                    "submit_decision"
                    if review_block_reason is None
                    else "inspect_governance_context"
                )
            ),
        )
        provenance_cards = [
            ProvenanceCardDTO.model_validate(item.model_dump())
            for item in lifecycle_summary.provenance_cards
        ]
        confidence_markers = [
            ConfidenceMarkerDTO.model_validate(item.model_dump())
            for item in lifecycle_summary.confidence_markers
        ]

        return ReviewerBundleWorkspaceDTO(
            reviewer_id=reviewer_id,
            context=context,
            decision_consequence_preview={
                "approved": "Package review state will move to approved and publish blockers can clear.",
                "rejected": "Package review state will move to rejected and publish must stop.",
                "changes_requested": "Bundle will remain a governance blocker until another approved decision arrives.",
            },
            lifecycle_summary=lifecycle_summary,
            surface_state=surface_state,
            provenance_cards=provenance_cards,
            confidence_markers=confidence_markers,
        )

    async def submit_decision(
        self,
        *,
        reviewer_id: str,
        bundle_id: str,
        decision: str,
        comment: str | None,
    ) -> str:
        result = await self._review_service.submit_decision(
            bundle_id,
            reviewer_id=reviewer_id,
            decision=decision,
            comment=comment,
        )
        return result.status
