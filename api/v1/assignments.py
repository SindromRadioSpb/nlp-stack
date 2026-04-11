from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel

from api.v1.dependencies import ensure_actor_match, require_actor_id
from app.container import get_container
from app.dto.assignments import AssignmentDTO
from app.services.assignment_service import AssignmentService


router = APIRouter()


class CreateAssignmentRequest(BaseModel):
    package_id: str
    package_version_id: str
    cohort_id: str
    title: str
    due_at: str | None = None
    grading_mode: str = "hybrid"
    created_by: str


def get_service() -> AssignmentService:
    return get_container().assignment_service()


@router.post("/", response_model=AssignmentDTO)
async def create_assignment(
    request: CreateAssignmentRequest,
    actor_id: str = Depends(require_actor_id),
    service: AssignmentService = Depends(get_service),
) -> AssignmentDTO:
    ensure_actor_match(actor_id, request.created_by)
    try:
        return await service.create_assignment(
            package_id=request.package_id,
            package_version_id=request.package_version_id,
            cohort_id=request.cohort_id,
            title=request.title,
            due_at=request.due_at,
            grading_mode=request.grading_mode,
            created_by=request.created_by,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.get("/", response_model=list[AssignmentDTO])
async def list_assignments(
    cohort_id: str | None = Query(default=None),
    status: str = Query("published"),
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    service: AssignmentService = Depends(get_service),
) -> list[AssignmentDTO]:
    return await service.list_assignments(
        cohort_id=cohort_id,
        status=status,
        skip=skip,
        limit=limit,
    )


@router.get("/{assignment_id}", response_model=AssignmentDTO)
async def get_assignment(
    assignment_id: str,
    service: AssignmentService = Depends(get_service),
) -> AssignmentDTO:
    assignment = await service.get_by_id(assignment_id)
    if assignment is None:
        raise HTTPException(status_code=404, detail="Assignment not found.")
    return assignment
