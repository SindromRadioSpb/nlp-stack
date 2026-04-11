from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel

from api.v1.dependencies import ensure_actor_match, require_actor_id
from app.container import get_container
from app.dto.glossary import GlossaryEntryDTO, ResolvedGlossaryDTO, TermCandidateDTO
from app.services.glossary_service import GlossaryService


router = APIRouter()


class CreateEntryRequest(BaseModel):
    scope_id: str
    source_term_he: str
    normalized_term_he: str
    target_term_ru: str
    explanation_ru: str | None = None
    owner_user_id: str


class ApproveEntryRequest(BaseModel):
    target_term_ru: str
    explanation_ru: str | None = None


def get_service() -> GlossaryService:
    return get_container().glossary_service()


@router.post("/candidates", response_model=list[TermCandidateDTO])
async def extract_candidates(
    package_id: str,
    actor_id: str = Depends(require_actor_id),
    service: GlossaryService = Depends(get_service),
) -> list[TermCandidateDTO]:
    try:
        return await service.extract_candidates(package_id, actor_id=actor_id)
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail=str(exc)) from exc


@router.get("/entries", response_model=list[GlossaryEntryDTO])
async def search_entries(
    query: str = Query("", max_length=200),
    scope_ids: list[str] = Query(default_factory=list),
    limit: int = Query(50, ge=1, le=200),
    service: GlossaryService = Depends(get_service),
) -> list[GlossaryEntryDTO]:
    return await service.search(query=query, scope_ids=scope_ids, limit=limit)


@router.post("/entries", response_model=GlossaryEntryDTO)
async def create_entry(
    request: CreateEntryRequest,
    actor_id: str = Depends(require_actor_id),
    service: GlossaryService = Depends(get_service),
) -> GlossaryEntryDTO:
    ensure_actor_match(actor_id, request.owner_user_id)
    try:
        return await service.create_entry(
            scope_id=request.scope_id,
            source_term_he=request.source_term_he,
            normalized_term_he=request.normalized_term_he,
            target_term_ru=request.target_term_ru,
            explanation_ru=request.explanation_ru,
            owner_user_id=request.owner_user_id,
        )
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.patch("/entries/{entry_id}", response_model=GlossaryEntryDTO)
async def approve_entry(
    entry_id: str,
    request: ApproveEntryRequest,
    actor_id: str = Depends(require_actor_id),
    service: GlossaryService = Depends(get_service),
) -> GlossaryEntryDTO:
    try:
        return await service.approve_entry(
            entry_id,
            actor_id=actor_id,
            target_term_ru=request.target_term_ru,
            explanation_ru=request.explanation_ru,
        )
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail=str(exc)) from exc


@router.get("/package/{package_id}/resolved", response_model=ResolvedGlossaryDTO)
async def get_resolved_glossary(
    package_id: str,
    service: GlossaryService = Depends(get_service),
) -> ResolvedGlossaryDTO:
    try:
        return await service.resolve_for_package(package_id)
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
