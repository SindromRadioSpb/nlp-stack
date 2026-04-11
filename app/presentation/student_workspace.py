from __future__ import annotations

from pathlib import Path

from fastapi import APIRouter, Depends, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

from app.container import get_container
from app.services.student_workspace_service import (
    StudentWorkspaceAccessError,
    StudentWorkspaceService,
)


router = APIRouter()
templates = Jinja2Templates(
    directory=str(Path(__file__).resolve().parents[1] / "templates")
)


def get_service() -> StudentWorkspaceService:
    return get_container().student_workspace_service()


def _render_error(
    *,
    request: Request,
    learner_id: str,
    status_code: int,
    title: str,
    detail: str,
) -> HTMLResponse:
    return templates.TemplateResponse(
        request=request,
        name="student_error.html",
        context={
            "request": request,
            "learner_id": learner_id,
            "title": title,
            "detail": detail,
        },
        status_code=status_code,
    )


@router.get("/workspace/student/{learner_id}", response_class=HTMLResponse)
async def student_home(
    request: Request,
    learner_id: str,
    service: StudentWorkspaceService = Depends(get_service),
) -> HTMLResponse:
    workspace = await service.get_home(learner_id=learner_id)
    return templates.TemplateResponse(
        request=request,
        name="student_home.html",
        context={
            "request": request,
            "workspace": workspace,
        },
    )


@router.get(
    "/workspace/student/{learner_id}/readings/{package_id}",
    response_class=HTMLResponse,
)
async def student_reading_workspace(
    request: Request,
    learner_id: str,
    package_id: str,
    unit_id: str | None = None,
    notice: str | None = None,
    service: StudentWorkspaceService = Depends(get_service),
) -> HTMLResponse:
    try:
        workspace = await service.get_reading_workspace(
            learner_id=learner_id,
            package_id=package_id,
            selected_unit_id=unit_id,
        )
    except LookupError:
        return _render_error(
            request=request,
            learner_id=learner_id,
            status_code=404,
            title="Reading package not found",
            detail="The requested package does not exist in the current workspace.",
        )
    except StudentWorkspaceAccessError as exc:
        title = "Package is not available for student reading"
        detail = exc.detail
        if exc.code == "package_review_blocked":
            title = "Package is blocked by review"
        elif exc.code == "package_not_published":
            title = "Package is not published yet"
        return _render_error(
            request=request,
            learner_id=learner_id,
            status_code=403,
            title=title,
            detail=detail,
        )

    return templates.TemplateResponse(
        request=request,
        name="student_reading_workspace.html",
        context={
            "request": request,
            "workspace": workspace,
            "notice": notice,
        },
    )
