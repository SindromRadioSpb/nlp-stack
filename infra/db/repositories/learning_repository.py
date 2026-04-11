from __future__ import annotations

from collections.abc import Sequence

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from infra.db.models.content_models import TextUnit
from infra.db.models.learning_models import LearningEvent, LearningState, SRSCard


class LearningStateRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_state(self, learner_id: str, package_id: str) -> LearningState | None:
        stmt = select(LearningState).where(
            LearningState.learner_id == learner_id,
            LearningState.package_id == package_id,
        )
        return (await self.session.execute(stmt)).scalar_one_or_none()

    async def create(self, learner_id: str, package_id: str, **kwargs) -> LearningState:
        row = LearningState(learner_id=learner_id, package_id=package_id, **kwargs)
        self.session.add(row)
        await self.session.flush()
        return row

    async def update_completion(
        self,
        learner_id: str,
        package_id: str,
        percent: float,
        text_unit_id: str | None = None,
    ) -> LearningState | None:
        row = await self.get_state(learner_id, package_id)
        if row is None:
            return None
        row.completion_percent = percent
        row.current_text_unit_id = text_unit_id
        await self.session.flush()
        return row

    async def update_weak_spots(
        self,
        learner_id: str,
        package_id: str,
        weak_spots: list,
    ) -> LearningState | None:
        row = await self.get_state(learner_id, package_id)
        if row is None:
            return None
        row.weak_spots_json = weak_spots
        await self.session.flush()
        return row

    async def update_recommendation(
        self, learner_id: str, package_id: str, action: str
    ) -> LearningState | None:
        row = await self.get_state(learner_id, package_id)
        if row is None:
            return None
        row.next_recommended_action = action
        await self.session.flush()
        return row

    async def upsert(self, **kwargs) -> LearningState:
        learner_id = kwargs["learner_id"]
        package_id = kwargs["package_id"]
        row = await self.get_state(learner_id, package_id)
        if row is None:
            row = LearningState(**kwargs)
            self.session.add(row)
        else:
            for key, value in kwargs.items():
                if hasattr(row, key):
                    setattr(row, key, value)
        await self.session.flush()
        return row

    async def list_for_learner(
        self,
        learner_id: str,
        limit: int = 100,
        offset: int = 0,
    ) -> list[LearningState]:
        stmt = (
            select(LearningState)
            .where(LearningState.learner_id == learner_id)
            .order_by(
                LearningState.last_seen_at.is_(None),
                LearningState.last_seen_at.desc(),
                LearningState.package_id.desc(),
            )
            .offset(offset)
            .limit(limit)
        )
        return list((await self.session.execute(stmt)).scalars().all())


class LearningEventRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_for_learner(
        self,
        learner_id: str,
        package_id: str | None = None,
        limit: int = 100,
        offset: int = 0,
    ) -> list[LearningEvent]:
        stmt = select(LearningEvent).where(LearningEvent.learner_id == learner_id)
        if package_id is not None:
            stmt = stmt.where(LearningEvent.package_id == package_id)
        stmt = (
            stmt.order_by(LearningEvent.learning_event_id.desc())
            .offset(offset)
            .limit(limit)
        )
        return list((await self.session.execute(stmt)).scalars().all())

    async def log(
        self,
        learner_id: str,
        package_id: str | None,
        event_type: str,
        payload: dict,
        learning_event_id: str,
    ) -> LearningEvent:
        row = LearningEvent(
            learning_event_id=learning_event_id,
            learner_id=learner_id,
            package_id=package_id,
            event_type=event_type,
            event_payload=payload,
        )
        self.session.add(row)
        await self.session.flush()
        return row

    async def bulk_log(self, events: Sequence[dict]) -> int:
        if not events:
            return 0
        rows = [LearningEvent(**item) for item in events]
        self.session.add_all(rows)
        await self.session.flush()
        return len(rows)


class SRSCardRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_due_queue(
        self,
        learner_id: str,
        now: str | None = None,
        limit: int = 100,
    ) -> list[SRSCard]:
        stmt = (
            select(SRSCard)
            .where(SRSCard.learner_id == learner_id)
            .order_by(SRSCard.due_at.asc())
            .limit(limit)
        )
        if now is not None:
            stmt = stmt.where(SRSCard.due_at <= now)
        return list((await self.session.execute(stmt)).scalars().all())

    async def get_for_learner(self, learner_id: str) -> list[SRSCard]:
        stmt = select(SRSCard).where(SRSCard.learner_id == learner_id)
        return list((await self.session.execute(stmt)).scalars().all())

    async def get_by_id(self, card_id: str) -> SRSCard | None:
        stmt = select(SRSCard).where(SRSCard.srs_card_id == card_id)
        return (await self.session.execute(stmt)).scalar_one_or_none()

    async def get_by_source_ref(
        self,
        learner_id: str,
        source_ref_type: str,
        source_ref_id: str,
    ) -> SRSCard | None:
        stmt = select(SRSCard).where(
            SRSCard.learner_id == learner_id,
            SRSCard.source_ref_type == source_ref_type,
            SRSCard.source_ref_id == source_ref_id,
        )
        return (await self.session.execute(stmt)).scalar_one_or_none()

    async def create(
        self,
        learner_id: str,
        source_ref_type: str,
        source_ref_id: str,
        due_at: str,
        **kwargs,
    ) -> SRSCard:
        row = SRSCard(
            learner_id=learner_id,
            source_ref_type=source_ref_type,
            source_ref_id=source_ref_id,
            due_at=due_at,
            **kwargs,
        )
        self.session.add(row)
        await self.session.flush()
        return row

    async def upsert(
        self,
        *,
        learner_id: str,
        source_ref_type: str,
        source_ref_id: str,
        due_at: str,
        review_stage: int = 0,
        ease_factor: float = 2.50,
        lapse_count: int = 0,
    ) -> SRSCard:
        row = await self.get_by_source_ref(
            learner_id=learner_id,
            source_ref_type=source_ref_type,
            source_ref_id=source_ref_id,
        )
        if row is None:
            row = SRSCard(
                srs_card_id=f"srs-{learner_id}-{source_ref_id}",
                learner_id=learner_id,
                source_ref_type=source_ref_type,
                source_ref_id=source_ref_id,
                due_at=due_at,
                review_stage=review_stage,
                ease_factor=ease_factor,
                lapse_count=lapse_count,
            )
            self.session.add(row)
        else:
            row.due_at = due_at
            row.review_stage = review_stage
            row.ease_factor = ease_factor
            row.lapse_count = lapse_count
        await self.session.flush()
        return row

    async def update_review(
        self,
        card_id: str,
        *,
        review_stage: int,
        ease_factor: float,
        due_at: str,
        lapse_count: int | None = None,
    ) -> SRSCard | None:
        row = await self.get_by_id(card_id)
        if row is None:
            return None
        row.review_stage = review_stage
        row.ease_factor = ease_factor
        row.due_at = due_at
        if lapse_count is not None:
            row.lapse_count = lapse_count
        await self.session.flush()
        return row

    async def record_lapse(self, card_id: str) -> SRSCard | None:
        row = await self.get_by_id(card_id)
        if row is None:
            return None
        row.lapse_count += 1
        await self.session.flush()
        return row

    async def get_due_queue_for_package(
        self,
        learner_id: str,
        package_id: str,
        now: str | None = None,
        limit: int = 100,
    ) -> list[SRSCard]:
        stmt = (
            select(SRSCard)
            .join(
                TextUnit,
                TextUnit.text_unit_id == SRSCard.source_ref_id,
            )
            .where(
                SRSCard.learner_id == learner_id,
                SRSCard.source_ref_type == "text_unit",
                TextUnit.package_id == package_id,
            )
            .order_by(SRSCard.due_at.asc())
            .limit(limit)
        )
        if now is not None:
            stmt = stmt.where(SRSCard.due_at <= now)
        return list((await self.session.execute(stmt)).scalars().all())


LearningStateRepositoryImpl = LearningStateRepository
LearningEventRepositoryImpl = LearningEventRepository
SRSCardRepositoryImpl = SRSCardRepository


class LearningRepositoryImpl:
    """Backward-compatible facade for old minimal repository usage."""

    def __init__(self, session: AsyncSession) -> None:
        self.states = LearningStateRepository(session)

    async def get_state(self, learner_id: str, package_id: str) -> LearningState | None:
        return await self.states.get_state(learner_id, package_id)
