from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from infra.db.models.telemetry_models import EvaluationRun


class EvaluationRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_by_id(self, evaluation_run_id: str) -> EvaluationRun | None:
        stmt = select(EvaluationRun).where(
            EvaluationRun.evaluation_run_id == evaluation_run_id
        )
        return (await self.session.execute(stmt)).scalar_one_or_none()

    async def list_recent(self, limit: int = 100) -> list[EvaluationRun]:
        stmt = (
            select(EvaluationRun)
            .order_by(EvaluationRun.evaluation_run_id.desc())
            .limit(limit)
        )
        return list((await self.session.execute(stmt)).scalars().all())

    async def create(self, **kwargs) -> EvaluationRun:
        row = EvaluationRun(**kwargs)
        self.session.add(row)
        await self.session.flush()
        return row

    async def update(self, evaluation_run_id: str, **kwargs) -> EvaluationRun | None:
        row = await self.get_by_id(evaluation_run_id)
        if row is None:
            return None
        for key, value in kwargs.items():
            if hasattr(row, key):
                setattr(row, key, value)
        await self.session.flush()
        return row
