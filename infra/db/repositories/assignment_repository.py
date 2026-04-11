from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from infra.db.models.assignment_models import Assignment, Submission


class AssignmentRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_by_id(self, assignment_id: str) -> Assignment | None:
        stmt = select(Assignment).where(Assignment.assignment_id == assignment_id)
        return (await self.session.execute(stmt)).scalar_one_or_none()

    async def get_for_cohort(
        self,
        cohort_id: str,
        status: str | None = None,
        limit: int = 100,
        offset: int = 0,
    ) -> list[Assignment]:
        stmt = select(Assignment).where(Assignment.cohort_id == cohort_id)
        if status is not None:
            stmt = stmt.where(Assignment.status == status)
        stmt = (
            stmt.order_by(Assignment.assignment_id.desc()).offset(offset).limit(limit)
        )
        return list((await self.session.execute(stmt)).scalars().all())

    async def get_published(
        self, limit: int = 100, offset: int = 0
    ) -> list[Assignment]:
        stmt = (
            select(Assignment)
            .where(Assignment.status == "published")
            .offset(offset)
            .limit(limit)
            .order_by(Assignment.assignment_id.desc())
        )
        return list((await self.session.execute(stmt)).scalars().all())

    async def get_for_package(
        self,
        package_id: str,
        status: str | None = None,
        limit: int = 100,
        offset: int = 0,
    ) -> list[Assignment]:
        stmt = select(Assignment).where(Assignment.package_id == package_id)
        if status is not None:
            stmt = stmt.where(Assignment.status == status)
        stmt = (
            stmt.order_by(Assignment.assignment_id.desc()).offset(offset).limit(limit)
        )
        return list((await self.session.execute(stmt)).scalars().all())

    async def create(self, **kwargs) -> Assignment:
        row = Assignment(**kwargs)
        self.session.add(row)
        await self.session.flush()
        return row

    async def update(self, assignment_id: str, **kwargs) -> Assignment | None:
        row = await self.get_by_id(assignment_id)
        if row is None:
            return None
        for key, value in kwargs.items():
            if hasattr(row, key):
                setattr(row, key, value)
        await self.session.flush()
        return row

    async def update_status(self, assignment_id: str, status: str) -> Assignment | None:
        return await self.update(assignment_id, status=status)

    async def delete(self, assignment_id: str) -> bool:
        row = await self.get_by_id(assignment_id)
        if row is None:
            return False
        await self.session.delete(row)
        await self.session.flush()
        return True


class SubmissionRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_by_id(self, submission_id: str) -> Submission | None:
        stmt = select(Submission).where(Submission.submission_id == submission_id)
        return (await self.session.execute(stmt)).scalar_one_or_none()

    async def get_for_assignment(self, assignment_id: str) -> list[Submission]:
        stmt = select(Submission).where(Submission.assignment_id == assignment_id)
        return list((await self.session.execute(stmt)).scalars().all())

    async def get_for_learner(
        self, learner_id: str, assignment_id: str
    ) -> Submission | None:
        stmt = select(Submission).where(
            Submission.learner_id == learner_id,
            Submission.assignment_id == assignment_id,
        )
        return (await self.session.execute(stmt)).scalar_one_or_none()

    async def create(self, assignment_id: str, learner_id: str, **kwargs) -> Submission:
        payload = dict(kwargs)
        payload["assignment_id"] = assignment_id
        payload["learner_id"] = learner_id
        row = Submission(**payload)
        self.session.add(row)
        await self.session.flush()
        return row

    async def update(self, submission_id: str, **kwargs) -> Submission | None:
        row = await self.get_by_id(submission_id)
        if row is None:
            return None
        for key, value in kwargs.items():
            if hasattr(row, key):
                setattr(row, key, value)
        await self.session.flush()
        return row

    async def update_score(
        self, submission_id: str, score: float, feedback: str | None = None
    ) -> Submission | None:
        row = await self.get_by_id(submission_id)
        if row is None:
            return None
        row.graded_score = score
        if feedback:
            payload = dict(row.submission_payload or {})
            payload["feedback"] = feedback
            row.submission_payload = payload
        await self.session.flush()
        return row


AssignmentRepositoryImpl = AssignmentRepository
SubmissionRepositoryImpl = SubmissionRepository
