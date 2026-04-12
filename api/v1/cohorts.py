from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel

from api.v1.dependencies import require_actor_id
from app.container import get_container
from app.dto.course_admin import CohortOperationalDTO
from app.services.cohort_service import CohortService
from app.services.course_service import CohortDTO


router = APIRouter()


class CreateCohortRequest(BaseModel):
    course_id: str
    title: str
    status: str = "draft"


class AddCohortMemberRequest(BaseModel):
    learner_id: str


def get_service() -> CohortService:
    return get_container().cohort_service()


@router.get("/", response_model=list[CohortDTO])
async def list_cohorts(
    course_id: str | None = Query(default=None),
    status: str | None = Query(default=None),
    service: CohortService = Depends(get_service),
) -> list[CohortDTO]:
    return await service.list_cohorts(course_id=course_id, status=status)


@router.post("/", response_model=CohortDTO)
async def create_cohort(
    request: CreateCohortRequest,
    actor_id: str = Depends(require_actor_id),
    service: CohortService = Depends(get_service),
) -> CohortDTO:
    try:
        return await service.create_cohort(
            actor_id=actor_id,
            course_id=request.course_id,
            title=request.title,
            status=request.status,
        )
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail=str(exc)) from exc


@router.get("/{cohort_id}", response_model=CohortOperationalDTO)
async def get_cohort(
    cohort_id: str,
    service: CohortService = Depends(get_service),
) -> CohortOperationalDTO:
    try:
        return await service.get_cohort_context(cohort_id=cohort_id)
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.post("/{cohort_id}/members", response_model=CohortOperationalDTO)
async def add_cohort_member(
    cohort_id: str,
    request: AddCohortMemberRequest,
    actor_id: str = Depends(require_actor_id),
    service: CohortService = Depends(get_service),
) -> CohortOperationalDTO:
    try:
        return await service.add_member(
            actor_id=actor_id,
            cohort_id=cohort_id,
            learner_id=request.learner_id,
        )
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail=str(exc)) from exc


@router.delete("/{cohort_id}/members/{user_id}", response_model=CohortOperationalDTO)
async def remove_cohort_member(
    cohort_id: str,
    user_id: str,
    actor_id: str = Depends(require_actor_id),
    service: CohortService = Depends(get_service),
) -> CohortOperationalDTO:
    try:
        return await service.remove_member(
            actor_id=actor_id,
            cohort_id=cohort_id,
            learner_id=user_id,
        )
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail=str(exc)) from exc
