from __future__ import annotations

from uuid import uuid4

from app.dto.course_admin import CohortMemberDTO, CohortOperationalDTO, CohortRefDTO
from app.services.course_service import CohortDTO
from infra.db.session import AsyncSessionFactory
from infra.db.unit_of_work import SQLAlchemyUnitOfWork


class CohortService:
    def __init__(self, session_factory: AsyncSessionFactory) -> None:
        self._session_factory = session_factory

    async def list_cohorts(
        self,
        *,
        course_id: str | None = None,
        status: str | None = None,
    ) -> list[CohortDTO]:
        async with SQLAlchemyUnitOfWork(self._session_factory) as uow:
            if course_id is not None:
                rows = await uow.cohorts.get_for_course(course_id)
            else:
                rows = await uow.cohorts.get_active_cohorts(limit=200, offset=0)
            if status is not None:
                rows = [row for row in rows if row.status == status]
            return [CohortDTO.model_validate(row.to_dict()) for row in rows]

    async def create_cohort(
        self,
        *,
        actor_id: str,
        course_id: str,
        title: str,
        status: str = "draft",
    ) -> CohortDTO:
        async with SQLAlchemyUnitOfWork(self._session_factory) as uow:
            course = await uow.courses.get_by_id(course_id)
            if course is None:
                raise LookupError("Course not found.")
            if course.owner_user_id != actor_id:
                raise PermissionError("Only course owner can create cohorts.")
            row = await uow.cohorts.create(
                cohort_id=f"cohort-{uuid4().hex[:12]}",
                course_id=course_id,
                title=title,
                status=status,
            )
            await uow.commit()
            return CohortDTO.model_validate(row.to_dict())

    async def get_cohort_context(self, *, cohort_id: str) -> CohortOperationalDTO:
        async with SQLAlchemyUnitOfWork(self._session_factory) as uow:
            cohort = await uow.cohorts.get_by_id(cohort_id)
            if cohort is None:
                raise LookupError("Cohort not found.")

            member_rows = await uow.cohort_members.get_for_cohort(cohort_id)
            assignments = await uow.assignments.get_for_cohort(cohort_id, status=None)

            published_assignments = [
                item for item in assignments if item.status == "published"
            ]
            assignment_package_ids = {item.package_id for item in published_assignments}

            learner_state_count = 0
            active_learner_ids: set[str] = set()
            for package_id in assignment_package_ids:
                for member in member_rows:
                    state = await uow.learning_states.get_state(
                        member.learner_id, package_id
                    )
                    if state is None:
                        continue
                    learner_state_count += 1
                    if float(state.completion_percent or 0) > 0:
                        active_learner_ids.add(member.learner_id)

            warnings: list[str] = []
            if not member_rows:
                warnings.append("No learners assigned to this cohort yet.")
            if not published_assignments:
                warnings.append("No published assignments are targeting this cohort.")

            return CohortOperationalDTO(
                cohort=CohortRefDTO.model_validate(cohort.to_dict()),
                members=[
                    CohortMemberDTO(
                        cohort_member_id=item.cohort_member_id,
                        cohort_id=item.cohort_id,
                        learner_id=item.learner_id,
                        learner_display_name=getattr(
                            item.learner, "display_name", None
                        ),
                        learner_email=getattr(item.learner, "email", None),
                    )
                    for item in member_rows
                ],
                assignment_count=len(assignments),
                published_assignment_count=len(published_assignments),
                learner_state_count=learner_state_count,
                active_learner_count=len(active_learner_ids),
                operational_warnings=warnings,
                next_meaningful_action=(
                    "add_members" if not member_rows else "publish_assignment"
                ),
            )

    async def add_member(
        self,
        *,
        actor_id: str,
        cohort_id: str,
        learner_id: str,
    ) -> CohortOperationalDTO:
        async with SQLAlchemyUnitOfWork(self._session_factory) as uow:
            cohort = await uow.cohorts.get_by_id(cohort_id)
            if cohort is None:
                raise LookupError("Cohort not found.")
            course = await uow.courses.get_by_id(cohort.course_id)
            if course is None:
                raise LookupError("Course not found.")
            if course.owner_user_id != actor_id:
                raise PermissionError("Only course owner can manage cohort members.")
            learner = await uow.users.get_by_id(learner_id)
            if learner is None:
                raise LookupError("Learner not found.")

            await uow.cohort_members.bulk_add_members(cohort_id, [learner_id])
            await uow.commit()
        return await self.get_cohort_context(cohort_id=cohort_id)

    async def remove_member(
        self,
        *,
        actor_id: str,
        cohort_id: str,
        learner_id: str,
    ) -> CohortOperationalDTO:
        async with SQLAlchemyUnitOfWork(self._session_factory) as uow:
            cohort = await uow.cohorts.get_by_id(cohort_id)
            if cohort is None:
                raise LookupError("Cohort not found.")
            course = await uow.courses.get_by_id(cohort.course_id)
            if course is None:
                raise LookupError("Course not found.")
            if course.owner_user_id != actor_id:
                raise PermissionError("Only course owner can manage cohort members.")
            members = await uow.cohort_members.get_for_cohort(cohort_id)
            target = next(
                (item for item in members if item.learner_id == learner_id), None
            )
            if target is None:
                raise LookupError("Cohort member not found.")
            await uow.cohort_members.remove_member(target.cohort_member_id)
            await uow.commit()
        return await self.get_cohort_context(cohort_id=cohort_id)
