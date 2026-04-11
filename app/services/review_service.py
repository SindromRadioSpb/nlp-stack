from __future__ import annotations

from uuid import uuid4

from app.dto.review import DiffResultDTO, ReviewBundleDTO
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
                payload={"queue_type": queue_type},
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

    async def assign_bundle(self, bundle_id: str, reviewer_id: str) -> ReviewBundleDTO:
        async with SQLAlchemyUnitOfWork(self._session_factory) as uow:
            row = await uow.review_bundles.assign(bundle_id, reviewer_id)
            if row is None:
                raise ValueError(f"Review bundle {bundle_id} not found.")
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
            bundle = await uow.review_bundles.get_by_id(bundle_id)
            if bundle is None:
                raise ValueError(f"Review bundle {bundle_id} not found.")
            await uow.review_decisions.create(
                decision_id=f"rd-{uuid4().hex[:12]}",
                review_bundle_id=bundle_id,
                reviewer_id=reviewer_id,
                decision=decision,
                comment=comment,
            )
            updated = await uow.review_bundles.apply_decision(bundle_id, decision)
            if updated is None:
                raise ValueError(f"Review bundle {bundle_id} not found.")
            await uow.audit.log(
                actor_user_id=reviewer_id,
                event_type="review_decision_submitted",
                artifact_type=bundle.artifact_type,
                artifact_id=bundle.artifact_id,
                payload={"decision": decision},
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
