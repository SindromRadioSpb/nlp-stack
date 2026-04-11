from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel

from api.v1.dependencies import ensure_actor_match, require_actor_id
from app.container import get_container
from app.services.course_service import CourseDTO, CourseService


router = APIRouter()


class CreateCourseRequest(BaseModel):
    title: str
    description: str | None = None
    owner_user_id: str
    organization_id: str | None = None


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
    service: CourseService = Depends(get_service),
) -> list[CourseDTO]:
    return await service.list_courses(organization_id=organization_id)


@router.get("/{course_id}", response_model=CourseDTO)
async def get_course(
    course_id: str,
    service: CourseService = Depends(get_service),
) -> CourseDTO:
    course = await service.get_by_id(course_id, include_modules=True)
    if course is None:
        raise HTTPException(status_code=404, detail="Course not found.")
    return course
