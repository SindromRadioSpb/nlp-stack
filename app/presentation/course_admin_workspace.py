from __future__ import annotations

from pathlib import Path

from fastapi import APIRouter, Depends, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

from app.container import get_container
from app.services.course_admin_workspace_service import CourseAdminWorkspaceService


router = APIRouter()
templates = Jinja2Templates(
    directory=str(Path(__file__).resolve().parents[1] / "templates")
)


def get_service() -> CourseAdminWorkspaceService:
    return get_container().course_admin_workspace_service()


def _render_error(
    *,
    request: Request,
    actor_id: str,
    status_code: int,
    title: str,
    detail: str,
) -> HTMLResponse:
    return templates.TemplateResponse(
        request=request,
        name="admin_error.html",
        context={
            "request": request,
            "actor_id": actor_id,
            "title": title,
            "detail": detail,
        },
        status_code=status_code,
    )


@router.get("/workspace/course-admin/{actor_id}", response_class=HTMLResponse)
async def course_admin_home(
    request: Request,
    actor_id: str,
    service: CourseAdminWorkspaceService = Depends(get_service),
) -> HTMLResponse:
    workspace = await service.get_home(actor_id=actor_id)
    return templates.TemplateResponse(
        request=request,
        name="course_home.html",
        context={"request": request, "workspace": workspace},
    )


@router.get(
    "/workspace/course-admin/{actor_id}/courses/{course_id}",
    response_class=HTMLResponse,
)
async def course_workspace(
    request: Request,
    actor_id: str,
    course_id: str,
    service: CourseAdminWorkspaceService = Depends(get_service),
) -> HTMLResponse:
    try:
        workspace = await service.get_course_workspace(
            actor_id=actor_id,
            course_id=course_id,
        )
    except LookupError:
        return _render_error(
            request=request,
            actor_id=actor_id,
            status_code=404,
            title="Course not found",
            detail="The requested course is outside the current operational scope.",
        )
    except PermissionError:
        return _render_error(
            request=request,
            actor_id=actor_id,
            status_code=403,
            title="Course is outside this operational scope",
            detail="Only the course owner can open this course workspace.",
        )
    return templates.TemplateResponse(
        request=request,
        name="course_workspace.html",
        context={"request": request, "workspace": workspace},
    )


@router.get(
    "/workspace/course-admin/{actor_id}/cohorts/{cohort_id}",
    response_class=HTMLResponse,
)
async def cohort_workspace(
    request: Request,
    actor_id: str,
    cohort_id: str,
    service: CourseAdminWorkspaceService = Depends(get_service),
) -> HTMLResponse:
    try:
        workspace = await service.get_cohort_workspace(
            actor_id=actor_id,
            cohort_id=cohort_id,
        )
    except LookupError:
        return _render_error(
            request=request,
            actor_id=actor_id,
            status_code=404,
            title="Cohort not found",
            detail="The requested cohort is outside the current operational scope.",
        )
    except PermissionError:
        return _render_error(
            request=request,
            actor_id=actor_id,
            status_code=403,
            title="Cohort is outside this operational scope",
            detail="Only the course owner can open this cohort workspace.",
        )
    return templates.TemplateResponse(
        request=request,
        name="cohort_workspace.html",
        context={"request": request, "workspace": workspace},
    )


@router.get("/workspace/admin/{actor_id}/library", response_class=HTMLResponse)
async def admin_library_workspace(
    request: Request,
    actor_id: str,
    service: CourseAdminWorkspaceService = Depends(get_service),
) -> HTMLResponse:
    try:
        workspace = await service.get_admin_library_workspace(actor_id=actor_id)
    except LookupError:
        return _render_error(
            request=request,
            actor_id=actor_id,
            status_code=404,
            title="Admin actor not found",
            detail="The requested actor is not present in the current organization scope.",
        )
    return templates.TemplateResponse(
        request=request,
        name="admin_library.html",
        context={"request": request, "workspace": workspace},
    )
