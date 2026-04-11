from __future__ import annotations

from pathlib import Path
from urllib.parse import urlencode

from fastapi import APIRouter, Depends, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates

from app.container import get_container
from app.services.teacher_workspace_service import TeacherWorkspaceService


router = APIRouter()
templates = Jinja2Templates(
    directory=str(Path(__file__).resolve().parents[1] / "templates")
)


def get_service() -> TeacherWorkspaceService:
    return get_container().teacher_workspace_service()


def _render_error(
    *,
    request: Request,
    teacher_id: str,
    status_code: int,
    title: str,
    detail: str,
) -> HTMLResponse:
    return templates.TemplateResponse(
        request=request,
        name="teacher_error.html",
        context={
            "request": request,
            "teacher_id": teacher_id,
            "title": title,
            "detail": detail,
        },
        status_code=status_code,
    )


@router.get("/workspace/teacher/{teacher_id}", response_class=HTMLResponse)
async def teacher_home(
    request: Request,
    teacher_id: str,
    notice: str | None = None,
    error: str | None = None,
    service: TeacherWorkspaceService = Depends(get_service),
) -> HTMLResponse:
    workspace = await service.get_home(teacher_id=teacher_id)
    return templates.TemplateResponse(
        request=request,
        name="teacher_home.html",
        context={
            "request": request,
            "workspace": workspace,
            "notice": notice,
            "error": error,
        },
    )


@router.post("/workspace/teacher/{teacher_id}/packages/create")
async def create_teacher_package(
    request: Request,
    teacher_id: str,
    service: TeacherWorkspaceService = Depends(get_service),
) -> RedirectResponse:
    form = await request.form()
    source_document_id = str(form.get("source_document_id") or "").strip()
    target_level = str(form.get("target_level") or "").strip()
    lesson_id = str(form.get("lesson_id") or "").strip() or None

    if not source_document_id or not target_level:
        params = urlencode({"error": "Source document and target level are required."})
        return RedirectResponse(
            url=f"/workspace/teacher/{teacher_id}?{params}",
            status_code=303,
        )

    try:
        package_id = await service.create_package(
            teacher_id=teacher_id,
            source_document_id=source_document_id,
            target_level=target_level,
            lesson_id=lesson_id,
        )
    except (LookupError, PermissionError, ValueError) as exc:
        params = urlencode({"error": str(exc)})
        return RedirectResponse(
            url=f"/workspace/teacher/{teacher_id}?{params}",
            status_code=303,
        )

    params = urlencode({"notice": "Package created from source document."})
    return RedirectResponse(
        url=f"/workspace/teacher/{teacher_id}/packages/{package_id}?{params}",
        status_code=303,
    )


@router.post("/workspace/teacher/{teacher_id}/packages/{package_id}/extract-candidates")
async def extract_teacher_candidates(
    teacher_id: str,
    package_id: str,
    service: TeacherWorkspaceService = Depends(get_service),
) -> RedirectResponse:
    try:
        created_count = await service.extract_glossary_candidates(
            teacher_id=teacher_id,
            package_id=package_id,
        )
        params = urlencode(
            {"notice": f"Glossary candidates extracted: {created_count} items."}
        )
    except (LookupError, PermissionError, ValueError) as exc:
        params = urlencode({"error": str(exc)})
    return RedirectResponse(
        url=f"/workspace/teacher/{teacher_id}/packages/{package_id}?{params}",
        status_code=303,
    )


@router.get(
    "/workspace/teacher/{teacher_id}/packages/{package_id}",
    response_class=HTMLResponse,
)
async def teacher_package_workspace(
    request: Request,
    teacher_id: str,
    package_id: str,
    notice: str | None = None,
    error: str | None = None,
    service: TeacherWorkspaceService = Depends(get_service),
) -> HTMLResponse:
    try:
        workspace = await service.get_package_workspace(
            teacher_id=teacher_id,
            package_id=package_id,
        )
    except LookupError:
        return _render_error(
            request=request,
            teacher_id=teacher_id,
            status_code=404,
            title="Authoring package not found",
            detail="The requested package is not available in the current teacher workspace.",
        )
    except PermissionError:
        return _render_error(
            request=request,
            teacher_id=teacher_id,
            status_code=403,
            title="Package is outside this authoring scope",
            detail="Only the package creator can open this authoring shell.",
        )

    return templates.TemplateResponse(
        request=request,
        name="teacher_package_workspace.html",
        context={
            "request": request,
            "workspace": workspace,
            "notice": notice,
            "error": error,
        },
    )
