from __future__ import annotations

from datetime import datetime, timezone
from uuid import uuid4

from app.dto.review import DiffResultDTO, ReviewBundleContextDTO, ReviewBundleDTO
from infra.db.session import AsyncSessionFactory
from infra.db.unit_of_work import SQLAlchemyUnitOfWork


class ReviewService:
    def __init__(self, session_factory: AsyncSessionFactory) -> None:
        self._session_factory = session_factory

    async def create_review_bundle(
        self,
        *,
        artifact_type: str,
        artifact_id: str,
        queue_type: str,
        severity: str,
        created_by: str,
    ) -> ReviewBundleDTO:
        async with SQLAlchemyUnitOfWork(self._session_factory) as uow:
            if artifact_type != "package":
                raise ValueError("Only package artifact_type is supported for review.")
            package = await uow.content_packages.get_by_id(artifact_id)
            if package is None:
                raise ValueError(f"Package {artifact_id} not found.")
            if package.current_version_id is None:
                raise ValueError("Package must have version snapshot before review.")
            row = await uow.review_bundles.create(
                review_bundle_id=f"rb-{uuid4().hex[:12]}",
                artifact_type=artifact_type,
                artifact_id=artifact_id,
                queue_type=queue_type,
                status="open",
                severity=severity,
                assigned_to=None,
                created_by=created_by,
            )
            await uow.audit.log(
                actor_user_id=created_by,
                event_type="review_bundle_created",
                artifact_type=artifact_type,
                artifact_id=artifact_id,
                payload={
                    "queue_type": queue_type,
                    "bundle_id": row.review_bundle_id,
                    "version_id": package.current_version_id,
                    "recorded_at": datetime.now(timezone.utc).isoformat(),
                },
            )
            await uow.commit()
            return ReviewBundleDTO.model_validate(row.to_dict())

    async def get_inbox(
        self,
        *,
        queue_type: str | None,
        status: str,
        limit: int,
    ) -> list[ReviewBundleDTO]:
        async with SQLAlchemyUnitOfWork(self._session_factory) as uow:
            rows = await uow.review_bundles.get_inbox(
                queue_type=queue_type or None,
                status=status,
                limit=limit,
            )
            return [ReviewBundleDTO.model_validate(row.to_dict()) for row in rows]

    async def get_bundle_context(self, *, bundle_id: str) -> ReviewBundleContextDTO:
        async with SQLAlchemyUnitOfWork(self._session_factory) as uow:
            bundle = await uow.review_bundles.get_by_id(bundle_id)
            if bundle is None:
                raise LookupError(f"Review bundle {bundle_id} not found.")

            versions = await uow.artifact_versions.get_for_artifact(
                bundle.artifact_type,
                bundle.artifact_id,
                limit=50,
            )
            version_lineage = [row.version_id for row in versions]

            latest_decision = await uow.review_decisions.get_latest(bundle_id)
            audit_events = await uow.audit.get_for_artifact(
                artifact_type=bundle.artifact_type,
                artifact_id=bundle.artifact_id,
                limit=50,
            )

            decision_preconditions = {
                "is_open": bundle.status == "open",
                "has_assignee": bundle.assigned_to is not None,
                "artifact_is_package": bundle.artifact_type == "package",
                "has_version_history": bool(version_lineage),
                "decision_allowed_for_assignee": (
                    bundle.status == "open" and bundle.assigned_to is not None
                ),
            }
            return ReviewBundleContextDTO(
                bundle=ReviewBundleDTO.model_validate(bundle.to_dict()),
                version_lineage=version_lineage,
                decision_preconditions=decision_preconditions,
                latest_decision=(
                    latest_decision.decision if latest_decision is not None else None
                ),
                audit_event_types_recent=[row.event_type for row in audit_events],
            )

    async def assign_bundle(
        self,
        bundle_id: str,
        reviewer_id: str,
        *,
        assigned_by: str,
    ) -> ReviewBundleDTO:
        async with SQLAlchemyUnitOfWork(self._session_factory) as uow:
            reviewer = await uow.users.get_by_id(reviewer_id)
            if reviewer is None:
                raise ValueError(f"Reviewer {reviewer_id} not found.")
            row = await uow.review_bundles.assign(bundle_id, reviewer_id)
            if row is None:
                raise ValueError(f"Review bundle {bundle_id} not found.")
            if row.status != "open":
                raise ValueError("Only open review bundle can be assigned.")
            await uow.audit.log(
                actor_user_id=assigned_by,
                event_type="review_bundle_assigned",
                artifact_type=row.artifact_type,
                artifact_id=row.artifact_id,
                payload={
                    "bundle_id": bundle_id,
                    "reviewer_id": reviewer_id,
                    "recorded_at": datetime.now(timezone.utc).isoformat(),
                },
            )
            await uow.commit()
            return ReviewBundleDTO.model_validate(row.to_dict())

    async def submit_decision(
        self,
        bundle_id: str,
        *,
        reviewer_id: str,
        decision: str,
        comment: str | None,
    ) -> ReviewBundleDTO:
        async with SQLAlchemyUnitOfWork(self._session_factory) as uow:
            normalized_decision = decision.strip().lower()
            if normalized_decision not in {"approved", "rejected", "changes_requested"}:
                raise ValueError(
                    "Decision must be one of: approved, rejected, changes_requested."
                )
            bundle = await uow.review_bundles.get_by_id(bundle_id)
            if bundle is None:
                raise ValueError(f"Review bundle {bundle_id} not found.")
            if bundle.status != "open":
                raise ValueError("Review bundle is already closed.")
            if bundle.assigned_to is not None and bundle.assigned_to != reviewer_id:
                raise PermissionError(
                    "Decision can be submitted only by assigned reviewer."
                )
            await uow.review_decisions.create(
                decision_id=f"rd-{uuid4().hex[:12]}",
                review_bundle_id=bundle_id,
                reviewer_id=reviewer_id,
                decision=normalized_decision,
                comment=comment,
            )
            updated = await uow.review_bundles.apply_decision(
                bundle_id, normalized_decision
            )
            if updated is None:
                raise ValueError(f"Review bundle {bundle_id} not found.")
            if bundle.artifact_type == "package":
                await uow.content_packages.update(
                    bundle.artifact_id,
                    review_state=updated.status,
                )
            await uow.audit.log(
                actor_user_id=reviewer_id,
                event_type="review_decision_submitted",
                artifact_type=bundle.artifact_type,
                artifact_id=bundle.artifact_id,
                payload={
                    "bundle_id": bundle_id,
                    "decision": normalized_decision,
                    "reviewer_id": reviewer_id,
                    "recorded_at": datetime.now(timezone.utc).isoformat(),
                },
            )
            await uow.commit()
            return ReviewBundleDTO.model_validate(updated.to_dict())

    async def get_diff(
        self,
        *,
        artifact_type: str,
        left_version_id: str,
        right_version_id: str,
    ) -> DiffResultDTO:
        async with SQLAlchemyUnitOfWork(self._session_factory) as uow:
            left = await uow.artifact_versions.get_by_id(left_version_id)
            right = await uow.artifact_versions.get_by_id(right_version_id)
            if left is None or right is None:
                raise ValueError("Both artifact versions must exist.")
            if (
                left.artifact_type != artifact_type
                or right.artifact_type != artifact_type
            ):
                raise ValueError("Artifact type mismatch for diff.")

            changes: dict[str, dict[str, str | None]] = {}
            for field in (
                "artifact_id",
                "parent_version_id",
                "payload_checksum",
                "diff_summary",
                "created_by",
            ):
                left_value = getattr(left, field)
                right_value = getattr(right, field)
                if left_value != right_value:
                    changes[field] = {"left": left_value, "right": right_value}

            return DiffResultDTO(
                left_version_id=left_version_id,
                right_version_id=right_version_id,
                changes=changes,
            )
