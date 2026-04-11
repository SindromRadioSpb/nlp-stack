from __future__ import annotations

from uuid import uuid4

from sqlalchemy import select

from app.dto.common import DTOModel
from infra.db.models.course_models import Course
from infra.db.session import AsyncSessionFactory
from infra.db.unit_of_work import SQLAlchemyUnitOfWork


class LessonDTO(DTOModel):
    lesson_id: str
    module_id: str
    title: str
    lesson_type: str
    source_mode: str
    publication_status: str
    current_version_id: str | None = None


class ModuleDTO(DTOModel):
    module_id: str
    course_id: str
    title: str
    order_index: int
    target_levels: list
    target_skills: list
    status: str
    lessons: list[LessonDTO] = []


class CohortDTO(DTOModel):
    cohort_id: str
    course_id: str
    title: str
    status: str


class CourseDTO(DTOModel):
    course_id: str
    organization_id: str | None = None
    title: str
    description: str | None = None
    owner_user_id: str | None = None
    status: str
    modules: list[ModuleDTO] = []
    cohorts: list[CohortDTO] = []


class CourseService:
    def __init__(self, session_factory: AsyncSessionFactory) -> None:
        self._session_factory = session_factory

    async def create_course(
        self,
        *,
        title: str,
        description: str | None,
        owner_user_id: str,
        organization_id: str | None,
    ) -> CourseDTO:
        async with SQLAlchemyUnitOfWork(self._session_factory) as uow:
            row = await uow.courses.create(
                course_id=f"course-{uuid4().hex[:12]}",
                organization_id=organization_id,
                title=title,
                description=description,
                owner_user_id=owner_user_id,
                status="draft",
            )
            await uow.commit()
            return CourseDTO.model_validate(row.to_dict())

    async def list_courses(self, organization_id: str | None = None) -> list[CourseDTO]:
        async with SQLAlchemyUnitOfWork(self._session_factory) as uow:
            if organization_id:
                rows = await uow.courses.get_all_for_org(organization_id)
            else:
                result = await uow.session.execute(
                    select(Course).order_by(Course.course_id.desc())
                )
                rows = list(result.scalars().all())
            return [CourseDTO.model_validate(row.to_dict()) for row in rows]

    async def get_by_id(
        self, course_id: str, *, include_modules: bool
    ) -> CourseDTO | None:
        async with SQLAlchemyUnitOfWork(self._session_factory) as uow:
            course = await uow.courses.get_by_id(course_id)
            if course is None:
                return None

            modules = []
            cohorts = []
            if include_modules:
                module_rows = await uow.modules.get_for_course(course_id)
                for module in module_rows:
                    lessons = await uow.lessons.get_for_module(module.module_id)
                    modules.append(
                        ModuleDTO(
                            **module.to_dict(),
                            lessons=[
                                LessonDTO.model_validate(item.to_dict())
                                for item in lessons
                            ],
                        )
                    )
                cohort_rows = await uow.cohorts.get_for_course(course_id)
                cohorts = [
                    CohortDTO.model_validate(item.to_dict()) for item in cohort_rows
                ]

            return CourseDTO(**course.to_dict(), modules=modules, cohorts=cohorts)
