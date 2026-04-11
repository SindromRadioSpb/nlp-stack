from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from infra.db.models.content_models import SearchIndexJob
from infra.db.models.telemetry_models import RetrievalTrace


class SearchIndexJobRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_for_package(self, package_id: str) -> SearchIndexJob | None:
        stmt = select(SearchIndexJob).where(SearchIndexJob.package_id == package_id)
        return (await self.session.execute(stmt)).scalar_one_or_none()

    async def create(self, package_id: str, **kwargs) -> SearchIndexJob:
        row = SearchIndexJob(package_id=package_id, **kwargs)
        self.session.add(row)
        await self.session.flush()
        return row

    async def mark_done(
        self, job_id: str, details: dict | None = None
    ) -> SearchIndexJob | None:
        row = await self.session.get(SearchIndexJob, job_id)
        if row is None:
            return None
        row.status = "done"
        if details is not None:
            row.details_json = details
        await self.session.flush()
        return row

    async def mark_done_for_package(self, package_id: str) -> None:
        row = await self.get_for_package(package_id)
        if row is None:
            await self.create(
                package_id=package_id,
                search_index_job_id=f"sij-{package_id}",
                status="done",
                details_json={},
            )
            return
        row.status = "done"
        await self.session.flush()

    async def mark_failed(self, job_id: str, error: str) -> SearchIndexJob | None:
        row = await self.session.get(SearchIndexJob, job_id)
        if row is None:
            return None
        row.status = "failed"
        details = dict(row.details_json or {})
        details["error"] = error
        row.details_json = details
        await self.session.flush()
        return row

    async def get_pending_jobs(self) -> list[SearchIndexJob]:
        stmt = select(SearchIndexJob).where(SearchIndexJob.status == "pending")
        return list((await self.session.execute(stmt)).scalars().all())


class RetrievalTraceRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_by_id(self, trace_id: str) -> RetrievalTrace | None:
        stmt = select(RetrievalTrace).where(
            RetrievalTrace.retrieval_trace_id == trace_id
        )
        return (await self.session.execute(stmt)).scalar_one_or_none()

    async def create(self, **kwargs) -> RetrievalTrace:
        row = RetrievalTrace(**kwargs)
        self.session.add(row)
        await self.session.flush()
        return row

    async def get_recent_queries(
        self, user_id: str | None, limit: int = 100
    ) -> list[RetrievalTrace]:
        stmt = select(RetrievalTrace)
        if user_id is not None:
            stmt = stmt.where(RetrievalTrace.created_by == user_id)
        stmt = stmt.order_by(RetrievalTrace.retrieval_trace_id.desc()).limit(limit)
        return list((await self.session.execute(stmt)).scalars().all())


SearchJobRepositoryImpl = SearchIndexJobRepository
SearchTraceRepositoryImpl = RetrievalTraceRepository
