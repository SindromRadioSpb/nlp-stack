from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query

from api.v1.dependencies import require_actor_id
from app.container import get_container
from app.dto.search import SearchContextPanelDTO, SearchResponseDTO
from app.services.search_service import SearchService


router = APIRouter()


def get_service() -> SearchService:
    return get_container().search_service()


@router.get("/", response_model=SearchResponseDTO)
async def search(
    q: str = Query(..., min_length=1),
    object_types: list[str] = Query(default=[]),
    actor_id: str = Depends(require_actor_id),
    service: SearchService = Depends(get_service),
) -> SearchResponseDTO:
    try:
        return await service.search(
            actor_id=actor_id,
            query=q,
            object_types=object_types or None,
        )
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.get(
    "/context/{object_type}/{object_id}",
    response_model=SearchContextPanelDTO,
)
async def search_context(
    object_type: str,
    object_id: str,
    actor_id: str = Depends(require_actor_id),
    service: SearchService = Depends(get_service),
) -> SearchContextPanelDTO:
    try:
        return await service.get_context_panel(
            actor_id=actor_id,
            object_type=object_type,
            object_id=object_id,
        )
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
