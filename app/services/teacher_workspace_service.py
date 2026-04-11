from __future__ import annotations

from app.dto.content import SourceDocumentDTO
from app.dto.workspace import (
    ConfidenceMarkerDTO,
    ProvenanceCardDTO,
    SurfaceStateDTO,
    TeacherPackageCardDTO,
    TeacherPackageWorkspaceDTO,
    TeacherWorkspaceHomeDTO,
)
from app.services.content_package_service import ContentPackageService
from app.services.glossary_service import GlossaryService
from app.services.package_lifecycle_service import PackageLifecycleService
from infra.db.session import AsyncSessionFactory
from infra.db.unit_of_work import SQLAlchemyUnitOfWork


class TeacherWorkspaceService:
    def __init__(
        self,
        *,
        session_factory: AsyncSessionFactory,
        content_package_service: ContentPackageService,
        glossary_service: GlossaryService,
        package_lifecycle_service: PackageLifecycleService,
    ) -> None:
        self._session_factory = session_factory
        self._content_package_service = content_package_service
        self._glossary_service = glossary_service
        self._package_lifecycle_service = package_lifecycle_service

    async def get_home(self, *, teacher_id: str) -> TeacherWorkspaceHomeDTO:
        async with SQLAlchemyUnitOfWork(self._session_factory) as uow:
            source_documents = await uow.source_documents.get_all_for_creator(
                teacher_id,
                limit=200,
                offset=0,
            )
            packages = await uow.content_packages.get_all_for_creator(
                teacher_id,
                limit=200,
                offset=0,
            )

        package_cards = [
            TeacherPackageCardDTO(
                package=await self._content_package_service.get_by_id(
                    package.package_id
                ),
                entry_label="Open authoring shell",
            )
            for package in packages
        ]
        package_cards = [item for item in package_cards if item.package is not None]

        if not source_documents and not package_cards:
            return TeacherWorkspaceHomeDTO(
                teacher_id=teacher_id,
                source_documents=[],
                packages=[],
                empty_state_title="No authoring assets yet",
                empty_state_detail=(
                    "Create the first source document or package to start the teacher workflow."
                ),
            )

        return TeacherWorkspaceHomeDTO(
            teacher_id=teacher_id,
            source_documents=[
                SourceDocumentDTO.model_validate(item.to_dict())
                for item in source_documents
            ],
            packages=package_cards,
        )

    async def get_package_workspace(
        self,
        *,
        teacher_id: str,
        package_id: str,
    ) -> TeacherPackageWorkspaceDTO:
        authoring_context = await self._content_package_service.get_authoring_context(
            package_id=package_id,
            actor_id=teacher_id,
        )
        glossary = await self._glossary_service.resolve_for_package(package_id)
        text_units = await self._content_package_service.get_text_units(
            package_id,
            skip=0,
            limit=500,
        )
        lifecycle_summary = await self._package_lifecycle_service.get_summary(
            package_id=package_id
        )
        reviewer_handoff = next(
            (
                handoff
                for handoff in lifecycle_summary.role_handoffs
                if handoff.label == "Teacher → Reviewer"
            ),
            None,
        )

        blockers: list[str] = []
        prerequisites = authoring_context.assignment_publish_prerequisites
        if not prerequisites["has_current_version"]:
            blockers.append(
                "Create a current version snapshot before assignment publish."
            )
        if not prerequisites["review_is_approved"]:
            blockers.append("Review approval is still required before publish.")
        if (
            authoring_context.glossary_readiness["candidate_count"] > 0
            and authoring_context.glossary_readiness["unresolved_candidate_count"] > 0
        ):
            blockers.append("Resolve glossary candidates before final publish review.")
        if not blockers:
            blockers.append(
                "No current blockers. This package is ready for the next release step."
            )

        surface_state = SurfaceStateDTO(
            availability_state="available",
            availability_reason="teacher_owned_package",
            loading_hint="Authoring shell keeps publish blockers, glossary readiness and lifecycle summary in one place.",
            publish_blockers=(
                []
                if blockers
                == [
                    "No current blockers. This package is ready for the next release step."
                ]
                else blockers
            ),
            stale_flags=lifecycle_summary.stale_dependencies,
            next_meaningful_action=(
                reviewer_handoff.next_action
                if reviewer_handoff is not None and reviewer_handoff.is_blocker
                else (
                    "publish_assignment"
                    if not surface_state_publish_blockers(blockers)
                    else "clear_publish_blockers"
                )
            ),
            review_block_reason=(
                "Review approval is still required before publish."
                if not prerequisites["review_is_approved"]
                else None
            ),
        )
        provenance_cards = [
            ProvenanceCardDTO.model_validate(item.model_dump())
            for item in lifecycle_summary.provenance_cards
        ]
        confidence_markers = [
            ConfidenceMarkerDTO.model_validate(item.model_dump())
            for item in lifecycle_summary.confidence_markers
        ]

        return TeacherPackageWorkspaceDTO(
            teacher_id=teacher_id,
            authoring_context=authoring_context,
            approved_glossary_entries_count=len(glossary.entries),
            text_units_count=len(text_units),
            publish_blockers=blockers,
            lifecycle_summary=lifecycle_summary,
            surface_state=surface_state,
            provenance_cards=provenance_cards,
            confidence_markers=confidence_markers,
        )

    async def create_package(
        self,
        *,
        teacher_id: str,
        source_document_id: str,
        target_level: str,
        package_kind: str = "reading",
        lesson_id: str | None = None,
    ) -> str:
        async with SQLAlchemyUnitOfWork(self._session_factory) as uow:
            document = await uow.source_documents.get_by_id(source_document_id)
            if document is None:
                raise LookupError(f"Source document {source_document_id} not found.")
            if document.created_by != teacher_id:
                raise PermissionError(
                    "Only source document creator can create a package from it."
                )
        package = await self._content_package_service.create_package_from_document(
            lesson_id=lesson_id,
            source_document_id=source_document_id,
            package_kind=package_kind,
            target_level=target_level,
            created_by=teacher_id,
        )
        return package.package_id

    async def extract_glossary_candidates(
        self,
        *,
        teacher_id: str,
        package_id: str,
    ) -> int:
        items = await self._glossary_service.extract_candidates(
            package_id,
            actor_id=teacher_id,
        )
        return len(items)


def surface_state_publish_blockers(blockers: list[str]) -> bool:
    return blockers != [
        "No current blockers. This package is ready for the next release step."
    ]
