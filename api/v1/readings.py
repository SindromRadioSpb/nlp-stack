from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel

from api.v1.dependencies import require_actor_id
from app.container import get_container
from app.dto.content import ContentPackageDTO, TextUnitDTO
from app.dto.learning import LearningStateDTO
from app.dto.nlp import HebrewAnalysisResultDTO
from app.services.content_package_service import ContentPackageService


router = APIRouter()


class ReadingProgressRequest(BaseModel):
    learner_id: str
    completion_percent: float
    current_text_unit_id: str | None = None
    next_recommended_action: str | None = None


def get_content_package_service() -> ContentPackageService:
    return get_container().content_package_service()


@router.get("/{package_id}", response_model=ContentPackageDTO)
async def get_reading_package(
    package_id: str,
    service: ContentPackageService = Depends(get_content_package_service),
) -> ContentPackageDTO:
    pkg = await service.get_by_id(package_id)
    if pkg is None:
        raise HTTPException(status_code=404, detail=f"Package {package_id} not found.")
    if pkg.status != "published":
        raise HTTPException(status_code=403, detail="Package is not published.")
    return pkg


@router.get("/{package_id}/units", response_model=list[TextUnitDTO])
async def get_text_units(
    package_id: str,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    service: ContentPackageService = Depends(get_content_package_service),
) -> list[TextUnitDTO]:
    return await service.get_text_units(package_id, skip=skip, limit=limit)


@router.get(
    "/{package_id}/units/{unit_id}/analysis",
    response_model=HebrewAnalysisResultDTO,
)
async def get_token_analysis(
    package_id: str,
    unit_id: str,
    service: ContentPackageService = Depends(get_content_package_service),
) -> HebrewAnalysisResultDTO:
    pkg = await service.get_by_id(package_id)
    if pkg is None:
        raise HTTPException(status_code=404, detail=f"Package {package_id} not found.")
    analysis = await service.analyze_text_unit(unit_id)
    if analysis is None:
        raise HTTPException(
            status_code=404,
            detail=f"Analysis for unit {unit_id} not found.",
        )
    return analysis


@router.post("/{package_id}/progress", response_model=LearningStateDTO)
async def update_reading_progress(
    package_id: str,
    request: ReadingProgressRequest,
    actor_id: str = Depends(require_actor_id),
    service: ContentPackageService = Depends(get_content_package_service),
) -> LearningStateDTO:
    if actor_id != request.learner_id:
        raise HTTPException(
            status_code=403,
            detail="Actor cannot update another learner progress.",
        )
    try:
        return await service.update_progress(
            package_id,
            learner_id=request.learner_id,
            completion_percent=request.completion_percent,
            current_text_unit_id=request.current_text_unit_id,
            next_recommended_action=request.next_recommended_action,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
