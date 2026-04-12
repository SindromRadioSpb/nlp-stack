from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel

from api.v1.dependencies import ensure_actor_match, require_actor_id
from app.container import get_container
from app.dto.course_admin import CourseOperationalContextDTO, PublishTargetsPreviewDTO
from app.services.course_service import CourseDTO, CourseService


router = APIRouter()


class CreateCourseRequest(BaseModel):
    title: str
    description: str | None = None
    owner_user_id: str
    organization_id: str | None = None


class UpdateCourseStatusRequest(BaseModel):
    status: str


class PublishTargetsRequest(BaseModel):
    package_id: str


def get_service() -> CourseService:
    return get_container().course_service()


@router.post("/", response_model=CourseDTO)
async def create_course(
    request: CreateCourseRequest,
    actor_id: str = Depends(require_actor_id),
    service: CourseService = Depends(get_service),
) -> CourseDTO:
    ensure_actor_match(actor_id, request.owner_user_id)
    return await service.create_course(
        title=request.title,
        description=request.description,
        owner_user_id=request.owner_user_id,
        organization_id=request.organization_id,
    )


@router.get("/", response_model=list[CourseDTO])
async def list_courses(
    organization_id: str | None = Query(default=None),
    status: str | None = Query(default=None),
    service: CourseService = Depends(get_service),
) -> list[CourseDTO]:
    try:
        return await service.list_courses(
            organization_id=organization_id, status=status
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.get("/{course_id}", response_model=CourseDTO)
async def get_course(
    course_id: str,
    service: CourseService = Depends(get_service),
) -> CourseDTO:
    course = await service.get_by_id(course_id, include_modules=True)
    if course is None:
        raise HTTPException(status_code=404, detail="Course not found.")
    return course


@router.get(
    "/{course_id}/operational-context",
    response_model=CourseOperationalContextDTO,
)
async def get_course_operational_context(
    course_id: str,
    actor_id: str = Depends(require_actor_id),
    service: CourseService = Depends(get_service),
) -> CourseOperationalContextDTO:
    try:
        return await service.get_operational_context(
            course_id=course_id,
            actor_id=actor_id,
        )
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail=str(exc)) from exc


@router.post(
    "/{course_id}/publish-targets",
    response_model=PublishTargetsPreviewDTO,
)
async def get_course_publish_targets(
    course_id: str,
    request: PublishTargetsRequest,
    actor_id: str = Depends(require_actor_id),
    service: CourseService = Depends(get_service),
) -> PublishTargetsPreviewDTO:
    try:
        return await service.get_publish_targets(
            course_id=course_id,
            package_id=request.package_id,
            actor_id=actor_id,
        )
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail=str(exc)) from exc


@router.post("/{course_id}/status", response_model=CourseDTO)
async def update_course_status(
    course_id: str,
    request: UpdateCourseStatusRequest,
    actor_id: str = Depends(require_actor_id),
    service: CourseService = Depends(get_service),
) -> CourseDTO:
    try:
        return await service.update_status(
            course_id=course_id,
            new_status=request.status,
            actor_id=actor_id,
        )
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
