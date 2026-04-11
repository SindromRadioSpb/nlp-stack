from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel

from api.v1.dependencies import require_actor_id
from app.container import get_container
from app.dto.content import ContentPackageDTO, TextUnitDTO
from app.dto.learning import LearningEventDTO, LearningStateDTO, SRSCardDTO
from app.dto.nlp import HebrewAnalysisResultDTO
from app.services.content_package_service import ContentPackageService
from app.services.learning_state_service import LearningStateService


router = APIRouter()


class ReadingProgressRequest(BaseModel):
    learner_id: str
    completion_percent: float
    current_text_unit_id: str | None = None
    next_recommended_action: str | None = None


class SRSReviewRequest(BaseModel):
    learner_id: str
    outcome: str


def get_content_package_service() -> ContentPackageService:
    return get_container().content_package_service()


def get_learning_state_service() -> LearningStateService:
    return get_container().learning_state_service()


@router.get("/srs/queue", response_model=list[SRSCardDTO])
async def get_srs_queue(
    learner_id: str = Query(..., min_length=1),
    package_id: str | None = Query(default=None),
    limit: int = Query(20, ge=1, le=200),
    actor_id: str = Depends(require_actor_id),
    service: LearningStateService = Depends(get_learning_state_service),
) -> list[SRSCardDTO]:
    if actor_id != learner_id:
        raise HTTPException(
            status_code=403,
            detail="Actor cannot read another learner SRS queue.",
        )
    return await service.get_due_srs_queue(
        learner_id=learner_id,
        package_id=package_id,
        limit=limit,
    )


@router.post("/srs/{card_id}/review", response_model=SRSCardDTO)
async def review_srs_card(
    card_id: str,
    request: SRSReviewRequest,
    actor_id: str = Depends(require_actor_id),
    service: LearningStateService = Depends(get_learning_state_service),
) -> SRSCardDTO:
    if actor_id != request.learner_id:
        raise HTTPException(
            status_code=403,
            detail="Actor cannot review another learner SRS card.",
        )
    try:
        return await service.review_srs_card(
            learner_id=request.learner_id,
            card_id=card_id,
            outcome=request.outcome,
        )
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail=str(exc)) from exc
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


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
    try:
        return await service.get_text_units(package_id, skip=skip, limit=limit)
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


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
    units = await service.get_text_units(package_id)
    if not any(unit.text_unit_id == unit_id for unit in units):
        raise HTTPException(
            status_code=400,
            detail="Requested text unit does not belong to the package.",
        )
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
    service: LearningStateService = Depends(get_learning_state_service),
) -> LearningStateDTO:
    if actor_id != request.learner_id:
        raise HTTPException(
            status_code=403,
            detail="Actor cannot update another learner progress.",
        )
    try:
        return await service.update_progress(
            package_id=package_id,
            learner_id=request.learner_id,
            completion_percent=request.completion_percent,
            current_text_unit_id=request.current_text_unit_id,
            next_recommended_action=request.next_recommended_action,
        )
    except ValueError as exc:
        await service.record_progress_rejection(
            learner_id=request.learner_id,
            requested_package_id=package_id,
            reason=str(exc),
            completion_percent=request.completion_percent,
            current_text_unit_id=request.current_text_unit_id,
        )
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.get("/{package_id}/progress", response_model=LearningStateDTO)
async def get_reading_progress(
    package_id: str,
    learner_id: str = Query(..., min_length=1),
    actor_id: str = Depends(require_actor_id),
    service: LearningStateService = Depends(get_learning_state_service),
) -> LearningStateDTO:
    if actor_id != learner_id:
        raise HTTPException(
            status_code=403,
            detail="Actor cannot read another learner progress.",
        )
    state = await service.get_state(learner_id=learner_id, package_id=package_id)
    if state is None:
        raise HTTPException(status_code=404, detail="Learning state not found.")
    return state


@router.get("/{package_id}/events", response_model=list[LearningEventDTO])
async def get_reading_events(
    package_id: str,
    learner_id: str = Query(..., min_length=1),
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    actor_id: str = Depends(require_actor_id),
    service: LearningStateService = Depends(get_learning_state_service),
) -> list[LearningEventDTO]:
    if actor_id != learner_id:
        raise HTTPException(
            status_code=403,
            detail="Actor cannot read another learner events.",
        )
    return await service.list_events(
        learner_id=learner_id,
        package_id=package_id,
        limit=limit,
        skip=skip,
    )
