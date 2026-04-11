from __future__ import annotations

from datetime import datetime, timezone
from uuid import uuid4

from app.dto.assignments import AssignmentDTO
from infra.db.session import AsyncSessionFactory
from infra.db.unit_of_work import SQLAlchemyUnitOfWork


class AssignmentService:
    def __init__(self, session_factory: AsyncSessionFactory) -> None:
        self._session_factory = session_factory

    async def create_assignment(
        self,
        *,
        package_id: str,
        package_version_id: str,
        cohort_id: str,
        title: str,
        due_at: str | None,
        grading_mode: str,
        created_by: str,
    ) -> AssignmentDTO:
        async with SQLAlchemyUnitOfWork(self._session_factory) as uow:
            package = await uow.content_packages.get_by_id(package_id)
            if package is None:
                raise ValueError(f"Package {package_id} not found.")
            if package.review_state != "approved":
                raise ValueError("Package must be approved before assignment publish.")

            version = await uow.artifact_versions.get_by_id(package_version_id)
            if version is None or version.artifact_id != package_id:
                raise ValueError("Package version snapshot mismatch.")

            cohort = await uow.cohorts.get_by_id(cohort_id)
            if cohort is None:
                raise ValueError(f"Cohort {cohort_id} not found.")

            row = await uow.assignments.create(
                assignment_id=f"as-{uuid4().hex[:12]}",
                package_id=package_id,
                package_version_id=package_version_id,
                cohort_id=cohort_id,
                title=title,
                due_at=due_at,
                visibility_mode="cohort",
                status="published",
                grading_mode=grading_mode,
                created_by=created_by,
            )
            await uow.audit.log(
                actor_user_id=created_by,
                event_type="assignment_published",
                artifact_type="assignment",
                artifact_id=row.assignment_id,
                payload={
                    "cohort_id": cohort_id,
                    "package_id": package_id,
                    "package_version_id": package_version_id,
                    "recorded_at": datetime.now(timezone.utc).isoformat(),
                },
            )
            await uow.commit()
            return AssignmentDTO.model_validate(row.to_dict())

    async def list_assignments(
        self,
        *,
        cohort_id: str | None,
        status: str,
        skip: int,
        limit: int,
    ) -> list[AssignmentDTO]:
        async with SQLAlchemyUnitOfWork(self._session_factory) as uow:
            if cohort_id:
                rows = await uow.assignments.get_for_cohort(
                    cohort_id,
                    status=status or None,
                    limit=limit,
                    offset=skip,
                )
            else:
                rows = await uow.assignments.get_published(limit=limit, offset=skip)
            return [AssignmentDTO.model_validate(row.to_dict()) for row in rows]

    async def get_by_id(self, assignment_id: str) -> AssignmentDTO | None:
        async with SQLAlchemyUnitOfWork(self._session_factory) as uow:
            row = await uow.assignments.get_by_id(assignment_id)
            if row is None:
                return None
            return AssignmentDTO.model_validate(row.to_dict())
