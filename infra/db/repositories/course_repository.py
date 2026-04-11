from __future__ import annotations

from collections.abc import Sequence

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload, selectinload

from infra.db.models.course_models import Cohort, CohortMember, Course, Lesson, Module


class CourseRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_by_id(self, course_id: str) -> Course | None:
        stmt = (
            select(Course)
            .options(selectinload(Course.modules), selectinload(Course.cohorts))
            .where(Course.course_id == course_id)
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def get_all_for_org(
        self, organization_id: str, limit: int = 100, offset: int = 0
    ) -> list[Course]:
        stmt = (
            select(Course)
            .where(Course.organization_id == organization_id)
            .offset(offset)
            .limit(limit)
            .order_by(Course.course_id.desc())
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def get_active_for_org(
        self, organization_id: str, limit: int = 100, offset: int = 0
    ) -> list[Course]:
        stmt = (
            select(Course)
            .where(Course.organization_id == organization_id, Course.status == "active")
            .offset(offset)
            .limit(limit)
            .order_by(Course.course_id.desc())
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def create(self, **kwargs) -> Course:
        row = Course(**kwargs)
        self.session.add(row)
        await self.session.flush()
        return row

    async def update(self, course_id: str, **kwargs) -> Course | None:
        row = await self.get_by_id(course_id)
        if row is None:
            return None
        for key, value in kwargs.items():
            if hasattr(row, key):
                setattr(row, key, value)
        await self.session.flush()
        return row

    async def update_status(self, course_id: str, status: str) -> Course | None:
        return await self.update(course_id, status=status)

    async def delete(self, course_id: str) -> bool:
        row = await self.get_by_id(course_id)
        if row is None:
            return False
        await self.session.delete(row)
        await self.session.flush()
        return True


class ModuleRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_for_course(self, course_id: str) -> list[Module]:
        stmt = (
            select(Module)
            .where(Module.course_id == course_id)
            .order_by(Module.order_index.asc())
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def get_by_id(self, module_id: str) -> Module | None:
        stmt = select(Module).where(Module.module_id == module_id)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def create(self, **kwargs) -> Module:
        row = Module(**kwargs)
        self.session.add(row)
        await self.session.flush()
        return row

    async def update(self, module_id: str, **kwargs) -> Module | None:
        row = await self.get_by_id(module_id)
        if row is None:
            return None
        for key, value in kwargs.items():
            if hasattr(row, key):
                setattr(row, key, value)
        await self.session.flush()
        return row

    async def delete(self, module_id: str) -> bool:
        row = await self.get_by_id(module_id)
        if row is None:
            return False
        await self.session.delete(row)
        await self.session.flush()
        return True


class LessonRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_for_module(self, module_id: str) -> list[Lesson]:
        stmt = (
            select(Lesson)
            .where(Lesson.module_id == module_id)
            .order_by(Lesson.lesson_id.asc())
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def get_by_id(self, lesson_id: str) -> Lesson | None:
        stmt = select(Lesson).where(Lesson.lesson_id == lesson_id)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def get_by_publication_status(
        self, status: str, limit: int = 100, offset: int = 0
    ) -> list[Lesson]:
        stmt = (
            select(Lesson)
            .where(Lesson.publication_status == status)
            .offset(offset)
            .limit(limit)
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def create(self, **kwargs) -> Lesson:
        row = Lesson(**kwargs)
        self.session.add(row)
        await self.session.flush()
        return row

    async def update(self, lesson_id: str, **kwargs) -> Lesson | None:
        row = await self.get_by_id(lesson_id)
        if row is None:
            return None
        for key, value in kwargs.items():
            if hasattr(row, key):
                setattr(row, key, value)
        await self.session.flush()
        return row

    async def update_version(self, lesson_id: str, version_id: str) -> Lesson | None:
        return await self.update(lesson_id, current_version_id=version_id)

    async def delete(self, lesson_id: str) -> bool:
        row = await self.get_by_id(lesson_id)
        if row is None:
            return False
        await self.session.delete(row)
        await self.session.flush()
        return True


class CohortRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_for_course(self, course_id: str) -> list[Cohort]:
        stmt = (
            select(Cohort)
            .where(Cohort.course_id == course_id)
            .order_by(Cohort.cohort_id.asc())
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def get_by_id(self, cohort_id: str) -> Cohort | None:
        stmt = select(Cohort).where(Cohort.cohort_id == cohort_id)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def get_active_cohorts(
        self, limit: int = 100, offset: int = 0
    ) -> list[Cohort]:
        stmt = (
            select(Cohort).where(Cohort.status == "active").offset(offset).limit(limit)
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def create(self, **kwargs) -> Cohort:
        row = Cohort(**kwargs)
        self.session.add(row)
        await self.session.flush()
        return row

    async def update(self, cohort_id: str, **kwargs) -> Cohort | None:
        row = await self.get_by_id(cohort_id)
        if row is None:
            return None
        for key, value in kwargs.items():
            if hasattr(row, key):
                setattr(row, key, value)
        await self.session.flush()
        return row

    async def update_status(self, cohort_id: str, status: str) -> Cohort | None:
        return await self.update(cohort_id, status=status)

    async def delete(self, cohort_id: str) -> bool:
        row = await self.get_by_id(cohort_id)
        if row is None:
            return False
        await self.session.delete(row)
        await self.session.flush()
        return True


class CohortMemberRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_for_cohort(self, cohort_id: str) -> list[CohortMember]:
        stmt = (
            select(CohortMember)
            .options(joinedload(CohortMember.learner))
            .where(CohortMember.cohort_id == cohort_id)
            .order_by(CohortMember.cohort_member_id.asc())
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def get_by_id(self, member_id: str) -> CohortMember | None:
        stmt = (
            select(CohortMember)
            .options(joinedload(CohortMember.learner), joinedload(CohortMember.cohort))
            .where(CohortMember.cohort_member_id == member_id)
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def get_learner_cohorts(self, learner_id: str) -> list[CohortMember]:
        stmt = (
            select(CohortMember)
            .options(joinedload(CohortMember.cohort))
            .where(CohortMember.learner_id == learner_id)
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def add_member(
        self, cohort_id: str, learner_id: str, cohort_member_id: str
    ) -> CohortMember:
        row = CohortMember(
            cohort_member_id=cohort_member_id,
            cohort_id=cohort_id,
            learner_id=learner_id,
        )
        self.session.add(row)
        await self.session.flush()
        return row

    async def create(self, **kwargs) -> CohortMember:
        row = CohortMember(**kwargs)
        self.session.add(row)
        await self.session.flush()
        return row

    async def remove_member(self, member_id: str) -> bool:
        row = await self.get_by_id(member_id)
        if row is None:
            return False
        await self.session.delete(row)
        await self.session.flush()
        return True

    async def delete(self, member_id: str) -> bool:
        return await self.remove_member(member_id)

    async def bulk_add_members(self, cohort_id: str, learner_ids: Sequence[str]) -> int:
        inserted = 0
        for learner_id in learner_ids:
            existing_stmt = select(CohortMember).where(
                CohortMember.cohort_id == cohort_id,
                CohortMember.learner_id == learner_id,
            )
            existing = (await self.session.execute(existing_stmt)).scalar_one_or_none()
            if existing is not None:
                continue
            row = CohortMember(
                cohort_member_id=f"cm-{cohort_id}-{learner_id}",
                cohort_id=cohort_id,
                learner_id=learner_id,
            )
            self.session.add(row)
            inserted += 1
        await self.session.flush()
        return inserted


CourseRepositoryImpl = CourseRepository
ModuleRepositoryImpl = ModuleRepository
LessonRepositoryImpl = LessonRepository
CohortRepositoryImpl = CohortRepository
CohortMemberRepositoryImpl = CohortMemberRepository
