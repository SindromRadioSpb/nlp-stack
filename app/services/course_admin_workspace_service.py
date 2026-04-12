from __future__ import annotations

from app.dto.workspace import (
    AdminLibraryWorkspaceDTO,
    CohortWorkspaceCardDTO,
    CohortWorkspaceDTO,
    CourseAdminHomeDTO,
    CourseWorkspaceCardDTO,
    CourseWorkspaceDTO,
    SurfaceStateDTO,
)
from app.services.admin_ops_service import AdminOpsService
from app.services.cohort_service import CohortService
from app.services.course_service import CourseService


class CourseAdminWorkspaceService:
    def __init__(
        self,
        *,
        course_service: CourseService,
        cohort_service: CohortService,
        admin_ops_service: AdminOpsService,
    ) -> None:
        self._course_service = course_service
        self._cohort_service = cohort_service
        self._admin_ops_service = admin_ops_service

    async def get_home(self, *, actor_id: str) -> CourseAdminHomeDTO:
        role_scope = await self._admin_ops_service.get_role_scope_context(
            actor_id=actor_id
        )
        library_context = await self._admin_ops_service.get_library_context(
            actor_id=actor_id
        )

        course_cards = [
            CourseWorkspaceCardDTO(
                course_id=item.course_id,
                title=item.title,
                status=item.status,
                entry_label="Open course workspace",
            )
            for item in library_context.courses
            if item.owner_user_id == actor_id
        ]
        cohort_cards: list[CohortWorkspaceCardDTO] = []
        for course_id in role_scope.owned_course_ids:
            operational = await self._course_service.get_operational_context(
                course_id=course_id,
                actor_id=actor_id,
            )
            cohort_cards.extend(
                [
                    CohortWorkspaceCardDTO(
                        cohort_id=item.cohort.cohort_id,
                        title=item.cohort.title,
                        status=item.cohort.status,
                        entry_label="Open cohort workspace",
                    )
                    for item in operational.cohorts
                ]
            )

        if not course_cards and not cohort_cards:
            return CourseAdminHomeDTO(
                actor_id=actor_id,
                courses=[],
                cohorts=[],
                role_scope=role_scope,
                library_context=library_context,
                empty_state_title="No institutional workspaces yet",
                empty_state_detail=(
                    "Create the first course or cohort to open course/admin operational surfaces."
                ),
            )

        return CourseAdminHomeDTO(
            actor_id=actor_id,
            courses=course_cards,
            cohorts=cohort_cards,
            role_scope=role_scope,
            library_context=library_context,
        )

    async def get_course_workspace(
        self,
        *,
        actor_id: str,
        course_id: str,
    ) -> CourseWorkspaceDTO:
        operational = await self._course_service.get_operational_context(
            course_id=course_id,
            actor_id=actor_id,
        )
        targets = []
        for module in operational.modules:
            for lesson in module.lessons:
                # package publish-target previews are built only for existing course packages.
                pass
        surface_state = SurfaceStateDTO(
            availability_state="available",
            availability_reason="course_owner_scope",
            loading_hint="Course workspace keeps cohorts, package reuse, publish targets and learner uptake in one place.",
            publish_blockers=[],
            stale_flags=operational.operational_warnings,
            next_meaningful_action=operational.next_meaningful_action,
        )
        return CourseWorkspaceDTO(
            actor_id=actor_id,
            operational_context=operational,
            publish_targets=targets,
            surface_state=surface_state,
        )

    async def get_cohort_workspace(
        self,
        *,
        actor_id: str,
        cohort_id: str,
    ) -> CohortWorkspaceDTO:
        cohort_context = await self._cohort_service.get_cohort_context(
            cohort_id=cohort_id
        )
        surface_state = SurfaceStateDTO(
            availability_state="available",
            availability_reason="managed_cohort_scope",
            loading_hint="Cohort workspace surfaces assignment reach and learner uptake for this target group.",
            publish_blockers=[],
            stale_flags=cohort_context.operational_warnings,
            next_meaningful_action=cohort_context.next_meaningful_action,
        )
        return CohortWorkspaceDTO(
            actor_id=actor_id,
            cohort_context=cohort_context,
            surface_state=surface_state,
        )

    async def get_admin_library_workspace(
        self,
        *,
        actor_id: str,
    ) -> AdminLibraryWorkspaceDTO:
        library_context = await self._admin_ops_service.get_library_context(
            actor_id=actor_id
        )
        role_scope = await self._admin_ops_service.get_role_scope_context(
            actor_id=actor_id
        )
        surface_state = SurfaceStateDTO(
            availability_state="available",
            availability_reason="organization_scope",
            loading_hint="Admin/library surface keeps shared objects close to role scope and publication state.",
            publish_blockers=[],
            stale_flags=library_context.operational_warnings,
            next_meaningful_action=library_context.next_meaningful_action,
        )
        return AdminLibraryWorkspaceDTO(
            actor_id=actor_id,
            library_context=library_context,
            role_scope=role_scope,
            surface_state=surface_state,
        )
