from __future__ import annotations

import hashlib
import json
from datetime import datetime
from uuid import uuid4

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload

from infra.db.models.review_models import (
    ArtifactVersion,
    AuditEvent,
    ExerciseItem,
    ExerciseSet,
    ReviewBundle,
    ReviewComment,
    ReviewDecision,
)


class ExerciseSetRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_by_id(self, exercise_set_id: str) -> ExerciseSet | None:
        stmt = select(ExerciseSet).where(ExerciseSet.exercise_set_id == exercise_set_id)
        return (await self.session.execute(stmt)).scalar_one_or_none()

    async def get_for_package(self, package_id: str) -> list[ExerciseSet]:
        stmt = select(ExerciseSet).where(ExerciseSet.package_id == package_id)
        return list((await self.session.execute(stmt)).scalars().all())

    async def create(self, **kwargs) -> ExerciseSet:
        row = ExerciseSet(**kwargs)
        self.session.add(row)
        await self.session.flush()
        return row

    async def update(self, exercise_set_id: str, **kwargs) -> ExerciseSet | None:
        row = await self.get_by_id(exercise_set_id)
        if row is None:
            return None
        for key, value in kwargs.items():
            if hasattr(row, key):
                setattr(row, key, value)
        await self.session.flush()
        return row

    async def delete(self, exercise_set_id: str) -> bool:
        row = await self.get_by_id(exercise_set_id)
        if row is None:
            return False
        await self.session.delete(row)
        await self.session.flush()
        return True


class ExerciseItemRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_by_id(self, item_id: str) -> ExerciseItem | None:
        stmt = select(ExerciseItem).where(ExerciseItem.item_id == item_id)
        return (await self.session.execute(stmt)).scalar_one_or_none()

    async def get_for_exercise_set(self, exercise_set_id: str) -> list[ExerciseItem]:
        stmt = (
            select(ExerciseItem)
            .where(ExerciseItem.exercise_set_id == exercise_set_id)
            .order_by(ExerciseItem.item_order.asc())
        )
        return list((await self.session.execute(stmt)).scalars().all())

    async def create(self, **kwargs) -> ExerciseItem:
        row = ExerciseItem(**kwargs)
        self.session.add(row)
        await self.session.flush()
        return row

    async def update(self, item_id: str, **kwargs) -> ExerciseItem | None:
        row = await self.get_by_id(item_id)
        if row is None:
            return None
        for key, value in kwargs.items():
            if hasattr(row, key):
                setattr(row, key, value)
        await self.session.flush()
        return row

    async def delete(self, item_id: str) -> bool:
        row = await self.get_by_id(item_id)
        if row is None:
            return False
        await self.session.delete(row)
        await self.session.flush()
        return True


class ReviewBundleRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_by_id(self, bundle_id: str) -> ReviewBundle | None:
        stmt = (
            select(ReviewBundle)
            .options(
                joinedload(ReviewBundle.assignee), joinedload(ReviewBundle.creator)
            )
            .where(ReviewBundle.review_bundle_id == bundle_id)
        )
        return (await self.session.execute(stmt)).scalar_one_or_none()

    async def get_inbox(
        self,
        queue_type: str | None = None,
        status: str | None = None,
        limit: int = 100,
        offset: int = 0,
    ) -> list[ReviewBundle]:
        stmt = select(ReviewBundle)
        if queue_type is not None:
            stmt = stmt.where(ReviewBundle.queue_type == queue_type)
        if status is not None:
            stmt = stmt.where(ReviewBundle.status == status)
        stmt = (
            stmt.order_by(ReviewBundle.review_bundle_id.desc())
            .offset(offset)
            .limit(limit)
        )
        return list((await self.session.execute(stmt)).scalars().all())

    async def get_for_artifact(
        self,
        artifact_type: str,
        artifact_id: str,
        limit: int = 20,
    ) -> list[ReviewBundle]:
        stmt = (
            select(ReviewBundle)
            .where(
                ReviewBundle.artifact_type == artifact_type,
                ReviewBundle.artifact_id == artifact_id,
            )
            .order_by(ReviewBundle.review_bundle_id.desc())
            .limit(limit)
        )
        return list((await self.session.execute(stmt)).scalars().all())

    async def get_assigned_to(
        self, reviewer_id: str, status: str | None = None
    ) -> list[ReviewBundle]:
        stmt = select(ReviewBundle).where(ReviewBundle.assigned_to == reviewer_id)
        if status is not None:
            stmt = stmt.where(ReviewBundle.status == status)
        stmt = stmt.order_by(ReviewBundle.review_bundle_id.desc())
        return list((await self.session.execute(stmt)).scalars().all())

    async def create(self, **kwargs) -> ReviewBundle:
        row = ReviewBundle(**kwargs)
        self.session.add(row)
        await self.session.flush()
        return row

    async def assign(self, bundle_id: str, reviewer_id: str) -> ReviewBundle | None:
        row = await self.get_by_id(bundle_id)
        if row is None:
            return None
        row.assigned_to = reviewer_id
        await self.session.flush()
        return row

    async def apply_decision(
        self, bundle_id: str, decision: str
    ) -> ReviewBundle | None:
        row = await self.get_by_id(bundle_id)
        if row is None:
            return None
        normalized_decision = decision.strip().lower()
        if normalized_decision in {"approve", "approved"}:
            row.status = "approved"
        elif normalized_decision in {"reject", "rejected"}:
            row.status = "rejected"
        else:
            row.status = "changes_requested"
        await self.session.flush()
        return row

    async def delete(self, bundle_id: str) -> bool:
        row = await self.get_by_id(bundle_id)
        if row is None:
            return False
        await self.session.delete(row)
        await self.session.flush()
        return True


class ReviewCommentRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_for_bundle(self, bundle_id: str) -> list[ReviewComment]:
        stmt = select(ReviewComment).where(ReviewComment.review_bundle_id == bundle_id)
        return list((await self.session.execute(stmt)).scalars().all())

    async def create(self, **kwargs) -> ReviewComment:
        row = ReviewComment(**kwargs)
        self.session.add(row)
        await self.session.flush()
        return row


class ReviewDecisionRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_for_bundle(self, bundle_id: str) -> list[ReviewDecision]:
        stmt = (
            select(ReviewDecision)
            .where(ReviewDecision.review_bundle_id == bundle_id)
            .order_by(ReviewDecision.decision_id.desc())
        )
        return list((await self.session.execute(stmt)).scalars().all())

    async def get_latest(self, bundle_id: str) -> ReviewDecision | None:
        stmt = (
            select(ReviewDecision)
            .where(ReviewDecision.review_bundle_id == bundle_id)
            .order_by(ReviewDecision.decision_id.desc())
            .limit(1)
        )
        return (await self.session.execute(stmt)).scalar_one_or_none()

    async def create(self, **kwargs) -> ReviewDecision:
        row = ReviewDecision(**kwargs)
        self.session.add(row)
        await self.session.flush()
        return row


class ArtifactVersionRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_by_id(self, version_id: str) -> ArtifactVersion | None:
        stmt = select(ArtifactVersion).where(ArtifactVersion.version_id == version_id)
        return (await self.session.execute(stmt)).scalar_one_or_none()

    async def get(self, version_id: str) -> ArtifactVersion | None:
        return await self.get_by_id(version_id)

    async def get_for_artifact(
        self, artifact_type: str, artifact_id: str, limit: int = 100
    ) -> list[ArtifactVersion]:
        stmt = (
            select(ArtifactVersion)
            .where(
                ArtifactVersion.artifact_type == artifact_type,
                ArtifactVersion.artifact_id == artifact_id,
            )
            .order_by(ArtifactVersion.version_id.desc())
            .limit(limit)
        )
        return list((await self.session.execute(stmt)).scalars().all())

    async def get_latest(
        self, artifact_type: str, artifact_id: str
    ) -> ArtifactVersion | None:
        stmt = (
            select(ArtifactVersion)
            .where(
                ArtifactVersion.artifact_type == artifact_type,
                ArtifactVersion.artifact_id == artifact_id,
            )
            .order_by(ArtifactVersion.version_id.desc())
            .limit(1)
        )
        return (await self.session.execute(stmt)).scalar_one_or_none()

    async def create(self, **kwargs) -> ArtifactVersion:
        row = ArtifactVersion(**kwargs)
        self.session.add(row)
        await self.session.flush()
        return row

    async def create_snapshot(
        self, artifact_type: str, artifact_id: str, payload: dict, created_by: str
    ) -> ArtifactVersion:
        serialized = json.dumps(payload, ensure_ascii=False, sort_keys=True)
        checksum = hashlib.sha256(serialized.encode("utf-8")).hexdigest()
        row = ArtifactVersion(
            version_id=f"ver-{checksum[:12]}-{int(datetime.utcnow().timestamp())}",
            artifact_type=artifact_type,
            artifact_id=artifact_id,
            payload_checksum=checksum,
            diff_summary="snapshot",
            created_by=created_by,
        )
        self.session.add(row)
        await self.session.flush()
        return row


class AuditEventRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_for_artifact(
        self,
        artifact_type: str,
        artifact_id: str,
        limit: int = 100,
        offset: int = 0,
    ) -> list[AuditEvent]:
        stmt = (
            select(AuditEvent)
            .where(
                AuditEvent.artifact_type == artifact_type,
                AuditEvent.artifact_id == artifact_id,
            )
            .order_by(AuditEvent.audit_event_id.desc())
            .offset(offset)
            .limit(limit)
        )
        return list((await self.session.execute(stmt)).scalars().all())

    async def log(
        self,
        actor_user_id: str | None,
        event_type: str,
        artifact_type: str | None = None,
        artifact_id: str | None = None,
        payload: dict | None = None,
    ) -> AuditEvent:
        row = AuditEvent(
            audit_event_id=f"ae-{uuid4().hex[:16]}",
            actor_user_id=actor_user_id,
            event_type=event_type,
            artifact_type=artifact_type,
            artifact_id=artifact_id,
            event_payload=payload or {},
        )
        self.session.add(row)
        await self.session.flush()
        return row

    async def get_recent_for_user(
        self, actor_user_id: str, limit: int = 100
    ) -> list[AuditEvent]:
        stmt = (
            select(AuditEvent)
            .where(AuditEvent.actor_user_id == actor_user_id)
            .order_by(AuditEvent.audit_event_id.desc())
            .limit(limit)
        )
        return list((await self.session.execute(stmt)).scalars().all())


ReviewBundleRepositoryImpl = ReviewBundleRepository
ReviewCommentRepositoryImpl = ReviewCommentRepository
ReviewDecisionRepositoryImpl = ReviewDecisionRepository
ArtifactVersionRepositoryImpl = ArtifactVersionRepository
AuditRepositoryImpl = AuditEventRepository
ExerciseSetRepositoryImpl = ExerciseSetRepository
ExerciseItemRepositoryImpl = ExerciseItemRepository
