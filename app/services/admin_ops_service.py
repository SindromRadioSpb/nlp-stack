from __future__ import annotations

from app.dto.course_admin import (
    AdminLibraryContextDTO,
    AdminRoleScopeContextDTO,
    CourseRefDTO,
    LibraryDocumentDTO,
    LibraryPackageDTO,
)
from infra.db.session import AsyncSessionFactory
from infra.db.unit_of_work import SQLAlchemyUnitOfWork


class AdminOpsService:
    def __init__(self, session_factory: AsyncSessionFactory) -> None:
        self._session_factory = session_factory

    async def get_library_context(self, *, actor_id: str) -> AdminLibraryContextDTO:
        async with SQLAlchemyUnitOfWork(self._session_factory) as uow:
            actor = await uow.users.get_by_id(actor_id)
            if actor is None:
                raise LookupError("Actor not found.")

            courses = (
                await uow.courses.get_all_for_org(
                    actor.organization_id, limit=200, offset=0
                )
                if actor.organization_id
                else []
            )
            source_documents = (
                await uow.source_documents.get_all_for_org(
                    actor.organization_id, limit=200, offset=0
                )
                if actor.organization_id
                else []
            )
            packages = (
                await uow.content_packages.get_all_for_org(
                    actor.organization_id, limit=200, offset=0
                )
                if actor.organization_id
                else []
            )
            package_counts_by_document: dict[str, int] = {}
            for package in packages:
                if package.source_document_id is None:
                    continue
                package_counts_by_document[package.source_document_id] = (
                    package_counts_by_document.get(package.source_document_id, 0) + 1
                )

            warnings: list[str] = []
            if not courses:
                warnings.append("No courses are registered for this organization yet.")
            if not packages:
                warnings.append(
                    "No content packages are available in the shared library yet."
                )

            return AdminLibraryContextDTO(
                organization_id=actor.organization_id,
                actor_id=actor_id,
                courses=[
                    CourseRefDTO.model_validate(item.to_dict()) for item in courses
                ],
                source_documents=[
                    LibraryDocumentDTO(
                        document_id=item.document_id,
                        title=item.title,
                        ingestion_status=item.ingestion_status,
                        created_by=item.created_by,
                        package_count=package_counts_by_document.get(
                            item.document_id, 0
                        ),
                    )
                    for item in source_documents
                ],
                packages=[
                    LibraryPackageDTO(
                        package_id=item.package_id,
                        lesson_id=item.lesson_id,
                        target_level=item.target_level,
                        status=item.status,
                        review_state=item.review_state,
                        created_by=item.created_by,
                    )
                    for item in packages
                ],
                operational_warnings=warnings,
                next_meaningful_action=(
                    "create_course" if not courses else "review_library_objects"
                ),
            )

    async def get_role_scope_context(
        self, *, actor_id: str
    ) -> AdminRoleScopeContextDTO:
        async with SQLAlchemyUnitOfWork(self._session_factory) as uow:
            actor = await uow.users.get_by_id(actor_id)
            if actor is None:
                raise LookupError("Actor not found.")

            owned_courses = (
                await uow.courses.get_all_for_org(
                    actor.organization_id, limit=200, offset=0
                )
                if actor.organization_id
                else []
            )
            owned_course_ids = [
                item.course_id
                for item in owned_courses
                if item.owner_user_id == actor_id
            ]
            created_packages = await uow.content_packages.get_all_for_creator(
                actor_id, limit=200, offset=0
            )
            assigned_bundles = await uow.review_bundles.get_assigned_to(actor_id)
            learner_memberships = await uow.cohort_members.get_learner_cohorts(actor_id)

            managed_cohort_ids: list[str] = []
            for course_id in owned_course_ids:
                cohorts = await uow.cohorts.get_for_course(course_id)
                managed_cohort_ids.extend(item.cohort_id for item in cohorts)

            notes: list[str] = []
            if owned_course_ids:
                notes.append("Course-owner scope is active.")
            if assigned_bundles:
                notes.append("Reviewer governance scope is active.")
            if learner_memberships:
                notes.append("Learner membership scope is active.")

            return AdminRoleScopeContextDTO(
                actor_id=actor_id,
                organization_id=actor.organization_id,
                owned_course_ids=owned_course_ids,
                managed_cohort_ids=managed_cohort_ids,
                created_package_ids=[item.package_id for item in created_packages],
                assigned_review_bundle_ids=[
                    item.review_bundle_id for item in assigned_bundles
                ],
                learner_membership_cohort_ids=[
                    item.cohort_id for item in learner_memberships
                ],
                operational_notes=notes
                or ["This actor currently has a narrow workspace scope."],
            )
