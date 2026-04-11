from __future__ import annotations

import re
from uuid import uuid4

from sqlalchemy import select

from app.dto.content import ContentPackageDTO, PackageAuthoringContextDTO, TextUnitDTO
from app.dto.learning import LearningStateDTO
from app.dto.nlp import (
    AmbiguityFlagDTO,
    DiacritizedFormDTO,
    HebrewAnalysisResultDTO,
    LemmaDTO,
    TokenDTO,
    WordFormAnalysisDTO,
)
from infra.db.models.content_models import ContentPackage
from infra.db.models.nlp_models import AmbiguityFlag, DiacritizedForm, WordFormAnalysis
from infra.db.session import AsyncSessionFactory
from infra.db.unit_of_work import SQLAlchemyUnitOfWork


class ContentPackageService:
    def __init__(self, session_factory: AsyncSessionFactory) -> None:
        self._session_factory = session_factory

    async def create_package_from_document(
        self,
        *,
        lesson_id: str | None,
        source_document_id: str,
        package_kind: str,
        target_level: str,
        created_by: str,
    ) -> ContentPackageDTO:
        async with SQLAlchemyUnitOfWork(self._session_factory) as uow:
            document = await uow.source_documents.get_by_id(source_document_id)
            if document is None:
                raise ValueError(f"Source document {source_document_id} not found.")
            package = await uow.content_packages.create(
                package_id=f"pkg-{uuid4().hex[:12]}",
                lesson_id=lesson_id,
                source_document_id=source_document_id,
                package_kind=package_kind,
                target_level=target_level,
                domain_tag=None,
                status="parsed",
                review_state="pending",
                current_version_id=None,
                created_by=created_by,
            )
            await uow.commit()
            return ContentPackageDTO.model_validate(package.to_dict())

    async def list_packages(
        self,
        *,
        skip: int = 0,
        limit: int = 50,
        status: str | None = None,
    ) -> list[ContentPackageDTO]:
        async with SQLAlchemyUnitOfWork(self._session_factory) as uow:
            if status:
                rows = await uow.content_packages.get_all_by_status(
                    status=status,
                    limit=limit,
                    offset=skip,
                )
            else:
                result = await uow.session.execute(
                    select(ContentPackage)
                    .order_by(ContentPackage.package_id.desc())
                    .offset(skip)
                    .limit(limit)
                )
                rows = list(result.scalars().all())
            return [ContentPackageDTO.model_validate(row.to_dict()) for row in rows]

    async def get_by_id(self, package_id: str) -> ContentPackageDTO | None:
        async with SQLAlchemyUnitOfWork(self._session_factory) as uow:
            row = await uow.content_packages.get_by_id(package_id)
            if row is None:
                return None
            return ContentPackageDTO.model_validate(row.to_dict())

    async def get_authoring_context(
        self,
        *,
        package_id: str,
        actor_id: str,
    ) -> PackageAuthoringContextDTO:
        async with SQLAlchemyUnitOfWork(self._session_factory) as uow:
            package = await uow.content_packages.get_by_id(package_id)
            if package is None:
                raise LookupError(f"Package {package_id} not found.")
            if package.created_by != actor_id:
                raise PermissionError(
                    "Only package creator can access authoring context."
                )

            source_ingestion_state: str | None = None
            if package.source_document_id is not None:
                source = await uow.source_documents.get_by_id(
                    package.source_document_id
                )
                if source is not None:
                    source_ingestion_state = source.ingestion_status

            term_candidates = await uow.term_candidates.get_for_package(package_id)
            scope_ids = await uow.glossary_scopes.resolve_scope_ids_for_package(
                package_id
            )
            approved_entries = await uow.glossary_entries.resolve_entries(scope_ids)
            glossary_readiness = {
                "candidate_count": len(term_candidates),
                "approved_entry_count": len(approved_entries),
                "unresolved_candidate_count": len(
                    [
                        item
                        for item in term_candidates
                        if item.candidate_status != "approved"
                    ]
                ),
            }

            has_current_version = package.current_version_id is not None
            assignment_publish_prerequisites = {
                "has_current_version": has_current_version,
                "review_is_approved": package.review_state == "approved",
                "package_status_is_published": package.status == "published",
                "can_publish_assignment": (
                    has_current_version and package.review_state == "approved"
                ),
            }
            return PackageAuthoringContextDTO(
                package=ContentPackageDTO.model_validate(package.to_dict()),
                source_ingestion_state=source_ingestion_state,
                glossary_readiness=glossary_readiness,
                assignment_publish_prerequisites=assignment_publish_prerequisites,
            )

    async def get_text_units(
        self,
        package_id: str,
        *,
        skip: int = 0,
        limit: int = 100,
    ) -> list[TextUnitDTO]:
        async with SQLAlchemyUnitOfWork(self._session_factory) as uow:
            package = await uow.content_packages.get_by_id(package_id)
            if package is None:
                raise LookupError(f"Package {package_id} not found.")
            units = await uow.text_units.get_for_package(package_id)
            sliced = units[skip : skip + limit]
            return [TextUnitDTO.model_validate(unit.to_dict()) for unit in sliced]

    async def adapt_to_level(
        self,
        package_id: str,
        target_level: str,
        *,
        actor_id: str,
    ) -> ContentPackageDTO:
        async with SQLAlchemyUnitOfWork(self._session_factory) as uow:
            package = await uow.content_packages.get_by_id(package_id)
            if package is None:
                raise ValueError(f"Package {package_id} not found.")
            if package.created_by != actor_id:
                raise PermissionError("Only package creator can adapt package level.")
            row = await uow.content_packages.update(
                package_id,
                target_level=target_level,
                status="adapted",
                review_state="pending",
            )
            if row is None:
                raise ValueError(f"Package {package_id} not found.")
            await uow.commit()
            return ContentPackageDTO.model_validate(row.to_dict())

    async def analyze_text_unit(
        self, text_unit_id: str
    ) -> HebrewAnalysisResultDTO | None:
        async with SQLAlchemyUnitOfWork(self._session_factory) as uow:
            unit = await uow.text_units.get_by_id(text_unit_id)
            if unit is None:
                return None

            tokens = await uow.tokens.get_for_text_unit(text_unit_id)
            if not tokens:
                return None

            token_ids = [token.token_id for token in tokens]
            analyses = list(
                (
                    await uow.session.execute(
                        select(WordFormAnalysis).where(
                            WordFormAnalysis.token_id.in_(token_ids)
                        )
                    )
                )
                .scalars()
                .all()
            )
            diacritized_forms = list(
                (
                    await uow.session.execute(
                        select(DiacritizedForm).where(
                            DiacritizedForm.token_id.in_(token_ids)
                        )
                    )
                )
                .scalars()
                .all()
            )
            flags = list(
                (
                    await uow.session.execute(
                        select(AmbiguityFlag).where(
                            AmbiguityFlag.token_id.in_(token_ids)
                        )
                    )
                )
                .scalars()
                .all()
            )

            lemmas = []
            for lemma_id in {
                analysis.lemma_id for analysis in analyses if analysis.lemma_id
            }:
                lemma = await uow.lemmas.get_by_id(lemma_id)
                if lemma is not None:
                    lemmas.append(lemma)

            return HebrewAnalysisResultDTO(
                text_unit_id=text_unit_id,
                tokens=[TokenDTO.model_validate(token.to_dict()) for token in tokens],
                analyses=[
                    WordFormAnalysisDTO.model_validate(item.to_dict())
                    for item in analyses
                ],
                lemmas=[LemmaDTO.model_validate(item.to_dict()) for item in lemmas],
                diacritized_forms=[
                    DiacritizedFormDTO.model_validate(item.to_dict())
                    for item in diacritized_forms
                ],
                ambiguity_flags=[
                    AmbiguityFlagDTO.model_validate(item.to_dict()) for item in flags
                ],
            )

    async def update_progress(
        self,
        package_id: str,
        *,
        learner_id: str,
        completion_percent: float,
        current_text_unit_id: str | None = None,
        next_recommended_action: str | None = None,
    ) -> LearningStateDTO:
        async with SQLAlchemyUnitOfWork(self._session_factory) as uow:
            package = await uow.content_packages.get_by_id(package_id)
            if package is None:
                raise ValueError(f"Package {package_id} not found.")

            row = await uow.learning_states.upsert(
                learner_id=learner_id,
                package_id=package_id,
                current_text_unit_id=current_text_unit_id,
                completion_percent=completion_percent,
                weak_spots_json=[],
                next_recommended_action=next_recommended_action,
                last_seen_at=None,
            )
            await uow.commit()
            return LearningStateDTO.model_validate(row.to_dict())

    @staticmethod
    def extract_terms_from_units(units: list[TextUnitDTO]) -> list[dict[str, str]]:
        seen: set[str] = set()
        extracted: list[dict[str, str]] = []
        for unit in units:
            for token in re.findall(
                r"[\u0590-\u05FF][\u0590-\u05FF'\"-]*", unit.source_text_he
            ):
                normalized = token.strip("'-\"").lower()
                if len(normalized) < 2 or normalized in seen:
                    continue
                seen.add(normalized)
                extracted.append(
                    {
                        "source_term_he": token,
                        "normalized_term_he": normalized,
                    }
                )
        return extracted
