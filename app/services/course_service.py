from __future__ import annotations

from uuid import uuid4

from sqlalchemy import select
from pydantic import Field

from app.dto.course_admin import (
    CohortRefDTO,
    CohortOperationalDTO,
    CourseRefDTO,
    CourseOperationalContextDTO,
    LessonRefDTO,
    ModuleRefDTO,
    PublishTargetDTO,
    PublishTargetsPreviewDTO,
)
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
    lessons: list[LessonDTO] = Field(default_factory=list)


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
    modules: list[ModuleDTO] = Field(default_factory=list)
    cohorts: list[CohortDTO] = Field(default_factory=list)


ALLOWED_COURSE_STATUSES = {"draft", "active", "archived"}
ALLOWED_STATUS_TRANSITIONS = {
    "draft": {"active", "archived"},
    "active": {"archived"},
    "archived": set(),
}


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

    async def list_courses(
        self,
        organization_id: str | None = None,
        status: str | None = None,
    ) -> list[CourseDTO]:
        if status is not None and status not in ALLOWED_COURSE_STATUSES:
            raise ValueError(
                f"Unsupported course status '{status}'. "
                f"Expected one of: {sorted(ALLOWED_COURSE_STATUSES)}"
            )
        async with SQLAlchemyUnitOfWork(self._session_factory) as uow:
            if organization_id and status == "active":
                rows = await uow.courses.get_active_for_org(organization_id)
            elif organization_id:
                rows = await uow.courses.get_all_for_org(organization_id)
            else:
                stmt = select(Course).order_by(Course.course_id.desc())
                if status is not None:
                    stmt = stmt.where(Course.status == status)
                result = await uow.session.execute(stmt)
                rows = list(result.scalars().all())
            if status is not None and organization_id:
                rows = [row for row in rows if row.status == status]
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

    async def get_operational_context(
        self,
        *,
        course_id: str,
        actor_id: str,
    ) -> CourseOperationalContextDTO:
        async with SQLAlchemyUnitOfWork(self._session_factory) as uow:
            course = await uow.courses.get_by_id(course_id)
            if course is None:
                raise LookupError("Course not found.")
            if course.owner_user_id != actor_id:
                raise PermissionError("Only course owner can open operational context.")

            module_rows = await uow.modules.get_for_course(course_id)
            cohort_rows = await uow.cohorts.get_for_course(course_id)
            lesson_ids = [
                item.lesson_id
                for module in module_rows
                for item in await uow.lessons.get_for_module(module.module_id)
            ]

            package_rows = []
            for lesson_id in lesson_ids:
                lesson_packages = await uow.content_packages.get_all_for_creator(
                    actor_id,
                    limit=500,
                    offset=0,
                )
                package_rows.extend(
                    [item for item in lesson_packages if item.lesson_id == lesson_id]
                )

            assignments = []
            learner_state_count = 0
            active_learners: set[str] = set()
            cohort_contexts: list[CohortOperationalDTO] = []
            for cohort in cohort_rows:
                members = await uow.cohort_members.get_for_cohort(cohort.cohort_id)
                cohort_assignments = await uow.assignments.get_for_cohort(
                    cohort.cohort_id,
                    status=None,
                    limit=500,
                    offset=0,
                )
                assignments.extend(cohort_assignments)
                package_ids = {item.package_id for item in cohort_assignments}
                local_state_count = 0
                local_active: set[str] = set()
                for package_id in package_ids:
                    for member in members:
                        state = await uow.learning_states.get_state(
                            member.learner_id, package_id
                        )
                        if state is None:
                            continue
                        local_state_count += 1
                        learner_state_count += 1
                        if float(state.completion_percent or 0) > 0:
                            local_active.add(member.learner_id)
                            active_learners.add(member.learner_id)
                cohort_contexts.append(
                    CohortOperationalDTO(
                        cohort=CohortRefDTO.model_validate(cohort.to_dict()),
                        members=[],
                        assignment_count=len(cohort_assignments),
                        published_assignment_count=len(
                            [
                                item
                                for item in cohort_assignments
                                if item.status == "published"
                            ]
                        ),
                        learner_state_count=local_state_count,
                        active_learner_count=len(local_active),
                        operational_warnings=(
                            ["No learners assigned to this cohort yet."]
                            if not members
                            else []
                        ),
                        next_meaningful_action=(
                            "add_members" if not members else "review_assignment_reach"
                        ),
                    )
                )

            published_packages = [
                item for item in package_rows if item.status == "published"
            ]
            pending_review_packages = [
                item
                for item in package_rows
                if item.review_state in {"pending", "open"}
            ]
            package_reuse_count = len({item.package_id for item in assignments})

            warnings: list[str] = []
            if not cohort_rows:
                warnings.append("No cohorts are attached to this course yet.")
            if not published_packages:
                warnings.append("No published packages are available for this course.")

            return CourseOperationalContextDTO(
                course=CourseRefDTO.model_validate(course.to_dict()),
                modules=[
                    ModuleRefDTO(
                        **module.to_dict(),
                        lessons=[
                            LessonRefDTO.model_validate(item.to_dict())
                            for item in await uow.lessons.get_for_module(
                                module.module_id
                            )
                        ],
                    )
                    for module in module_rows
                ],
                cohorts=cohort_contexts,
                content_package_count=len(package_rows),
                published_package_count=len(published_packages),
                pending_review_package_count=len(pending_review_packages),
                assignment_count=len(assignments),
                published_assignment_count=len(
                    [item for item in assignments if item.status == "published"]
                ),
                package_reuse_count=package_reuse_count,
                learner_state_count=learner_state_count,
                active_learner_count=len(active_learners),
                operational_warnings=warnings,
                next_meaningful_action=(
                    "create_cohort" if not cohort_rows else "review_publish_targets"
                ),
            )

    async def get_publish_targets(
        self,
        *,
        course_id: str,
        package_id: str,
        actor_id: str,
    ) -> PublishTargetsPreviewDTO:
        async with SQLAlchemyUnitOfWork(self._session_factory) as uow:
            course = await uow.courses.get_by_id(course_id)
            if course is None:
                raise LookupError("Course not found.")
            if course.owner_user_id != actor_id:
                raise PermissionError("Only course owner can inspect publish targets.")
            package = await uow.content_packages.get_by_id(package_id)
            if package is None:
                raise LookupError("Package not found.")

            blockers: list[str] = []
            if package.status != "published":
                blockers.append(
                    "Package must be published before assignment targeting."
                )
            if package.review_state != "approved":
                blockers.append("Review must be approved before assignment publish.")
            if package.current_version_id is None:
                blockers.append("Current version snapshot is missing.")

            cohort_rows = await uow.cohorts.get_for_course(course_id)
            targets: list[PublishTargetDTO] = []
            for cohort in cohort_rows:
                members = await uow.cohort_members.get_for_cohort(cohort.cohort_id)
                assignments = await uow.assignments.get_for_cohort(
                    cohort.cohort_id,
                    status=None,
                    limit=200,
                    offset=0,
                )
                local_blockers = list(blockers)
                if not members:
                    local_blockers.append("Cohort has no learners.")
                targets.append(
                    PublishTargetDTO(
                        cohort_id=cohort.cohort_id,
                        cohort_title=cohort.title,
                        member_count=len(members),
                        assignment_count=len(assignments),
                        can_publish=not local_blockers,
                        blockers=local_blockers,
                    )
                )

            return PublishTargetsPreviewDTO(
                course_id=course_id,
                package_id=package_id,
                package_status=package.status,
                review_state=package.review_state,
                targets=targets,
                publish_blockers=blockers,
                next_meaningful_action=(
                    "approve_review" if blockers else "publish_assignment"
                ),
            )

    async def update_status(
        self,
        *,
        course_id: str,
        new_status: str,
        actor_id: str,
    ) -> CourseDTO:
        if new_status not in ALLOWED_COURSE_STATUSES:
            raise ValueError(
                f"Unsupported course status '{new_status}'. "
                f"Expected one of: {sorted(ALLOWED_COURSE_STATUSES)}"
            )

        async with SQLAlchemyUnitOfWork(self._session_factory) as uow:
            course = await uow.courses.get_by_id(course_id)
            if course is None:
                raise LookupError("Course not found.")
            if course.owner_user_id != actor_id:
                raise PermissionError("Only course owner can change course status.")
            if course.status == new_status:
                return CourseDTO.model_validate(course.to_dict())

            allowed_transitions = ALLOWED_STATUS_TRANSITIONS.get(course.status, set())
            if new_status not in allowed_transitions:
                raise ValueError(
                    f"Invalid status transition '{course.status}' -> '{new_status}'."
                )

            updated = await uow.courses.update_status(course_id, new_status)
            if updated is None:
                raise LookupError("Course not found.")
            await uow.commit()
            return CourseDTO.model_validate(updated.to_dict())
