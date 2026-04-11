from __future__ import annotations

from uuid import uuid4

from app.dto.glossary import GlossaryEntryDTO, ResolvedGlossaryDTO, TermCandidateDTO
from app.services.content_package_service import ContentPackageService
from infra.db.session import AsyncSessionFactory
from infra.db.unit_of_work import SQLAlchemyUnitOfWork


class GlossaryService:
    def __init__(self, session_factory: AsyncSessionFactory) -> None:
        self._session_factory = session_factory
        self._content_service = ContentPackageService(session_factory)

    async def extract_candidates(self, package_id: str) -> list[TermCandidateDTO]:
        units = await self._content_service.get_text_units(package_id)
        extracted = self._content_service.extract_terms_from_units(units)

        async with SQLAlchemyUnitOfWork(self._session_factory) as uow:
            candidates: list[TermCandidateDTO] = []
            for index, item in enumerate(extracted, start=1):
                row = await uow.term_candidates.upsert(
                    term_candidate_id=f"tc-{package_id}-{index}",
                    package_id=package_id,
                    source_term_he=item["source_term_he"],
                    normalized_term_he=item["normalized_term_he"],
                    candidate_translation_ru=None,
                    confidence=0.5,
                    candidate_status="new",
                )
                candidates.append(TermCandidateDTO.model_validate(row.to_dict()))
            await uow.commit()
            return candidates

    async def search(
        self,
        *,
        query: str,
        scope_ids: list[str],
        limit: int,
    ) -> list[GlossaryEntryDTO]:
        async with SQLAlchemyUnitOfWork(self._session_factory) as uow:
            entries = await uow.glossary_entries.search_in_scope(
                query, scope_ids, limit=limit
            )
            return [
                GlossaryEntryDTO.model_validate(entry.to_dict()) for entry in entries
            ]

    async def create_entry(
        self,
        *,
        scope_id: str,
        source_term_he: str,
        normalized_term_he: str,
        target_term_ru: str,
        explanation_ru: str | None,
        owner_user_id: str,
    ) -> GlossaryEntryDTO:
        async with SQLAlchemyUnitOfWork(self._session_factory) as uow:
            row = await uow.glossary_entries.create(
                glossary_entry_id=f"ge-{uuid4().hex[:12]}",
                scope_id=scope_id,
                source_term_he=source_term_he,
                normalized_term_he=normalized_term_he,
                target_term_ru=target_term_ru,
                explanation_ru=explanation_ru,
                domain_tag=None,
                status="candidate",
                provenance="api",
                owner_user_id=owner_user_id,
            )
            await uow.commit()
            return GlossaryEntryDTO.model_validate(row.to_dict())

    async def approve_entry(
        self,
        entry_id: str,
        *,
        target_term_ru: str,
        explanation_ru: str | None,
    ) -> GlossaryEntryDTO:
        async with SQLAlchemyUnitOfWork(self._session_factory) as uow:
            row = await uow.glossary_entries.approve(
                entry_id,
                target_term_ru=target_term_ru,
                explanation_ru=explanation_ru,
                provenance="approved",
            )
            if row is None:
                raise ValueError(f"Glossary entry {entry_id} not found.")
            await uow.commit()
            return GlossaryEntryDTO.model_validate(row.to_dict())

    async def resolve_for_package(self, package_id: str) -> ResolvedGlossaryDTO:
        async with SQLAlchemyUnitOfWork(self._session_factory) as uow:
            scope_ids = await uow.glossary_scopes.resolve_scope_ids_for_package(
                package_id
            )
            entries = await uow.glossary_entries.resolve_entries(scope_ids)
            phrases = await uow.phrase_bank.resolve_entries(scope_ids)
            return ResolvedGlossaryDTO(
                scope_ids=scope_ids,
                entries=[
                    GlossaryEntryDTO.model_validate(item.to_dict()) for item in entries
                ],
                phrase_entries=[item.to_dict() for item in phrases],
            )
