from __future__ import annotations

from pathlib import Path
from urllib.parse import urlencode

from fastapi import APIRouter, Depends, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates

from app.container import get_container
from app.services.reviewer_workspace_service import ReviewerWorkspaceService


router = APIRouter()
templates = Jinja2Templates(
    directory=str(Path(__file__).resolve().parents[1] / "templates")
)


def get_service() -> ReviewerWorkspaceService:
    return get_container().reviewer_workspace_service()


def _render_error(
    *,
    request: Request,
    reviewer_id: str,
    status_code: int,
    title: str,
    detail: str,
) -> HTMLResponse:
    return templates.TemplateResponse(
        request=request,
        name="reviewer_error.html",
        context={
            "request": request,
            "reviewer_id": reviewer_id,
            "title": title,
            "detail": detail,
        },
        status_code=status_code,
    )


@router.get("/workspace/reviewer/{reviewer_id}", response_class=HTMLResponse)
async def reviewer_home(
    request: Request,
    reviewer_id: str,
    notice: str | None = None,
    error: str | None = None,
    service: ReviewerWorkspaceService = Depends(get_service),
) -> HTMLResponse:
    workspace = await service.get_home(reviewer_id=reviewer_id)
    return templates.TemplateResponse(
        request=request,
        name="reviewer_home.html",
        context={
            "request": request,
            "workspace": workspace,
            "notice": notice,
            "error": error,
        },
    )


@router.post("/workspace/reviewer/{reviewer_id}/bundles/{bundle_id}/decision")
async def reviewer_submit_decision(
    request: Request,
    reviewer_id: str,
    bundle_id: str,
    service: ReviewerWorkspaceService = Depends(get_service),
) -> RedirectResponse:
    form = await request.form()
    decision = str(form.get("decision") or "").strip()
    comment = str(form.get("comment") or "").strip() or None

    if not decision:
        params = urlencode({"error": "Decision is required."})
        return RedirectResponse(
            url=f"/workspace/reviewer/{reviewer_id}/bundles/{bundle_id}?{params}",
            status_code=303,
        )

    try:
        updated_status = await service.submit_decision(
            reviewer_id=reviewer_id,
            bundle_id=bundle_id,
            decision=decision,
            comment=comment,
        )
        params = urlencode(
            {"notice": f"Decision submitted. Bundle status: {updated_status}."}
        )
    except (LookupError, PermissionError, ValueError) as exc:
        params = urlencode({"error": str(exc)})

    return RedirectResponse(
        url=f"/workspace/reviewer/{reviewer_id}/bundles/{bundle_id}?{params}",
        status_code=303,
    )


@router.get(
    "/workspace/reviewer/{reviewer_id}/bundles/{bundle_id}",
    response_class=HTMLResponse,
)
async def reviewer_bundle_workspace(
    request: Request,
    reviewer_id: str,
    bundle_id: str,
    notice: str | None = None,
    error: str | None = None,
    service: ReviewerWorkspaceService = Depends(get_service),
) -> HTMLResponse:
    try:
        workspace = await service.get_bundle_workspace(
            reviewer_id=reviewer_id,
            bundle_id=bundle_id,
        )
    except LookupError:
        return _render_error(
            request=request,
            reviewer_id=reviewer_id,
            status_code=404,
            title="Review bundle not found",
            detail="The requested governance bundle is not available in the current reviewer workspace.",
        )
    except PermissionError:
        return _render_error(
            request=request,
            reviewer_id=reviewer_id,
            status_code=403,
            title="Bundle is outside this governance scope",
            detail="Only the assigned reviewer can open this governance shell.",
        )

    return templates.TemplateResponse(
        request=request,
        name="reviewer_bundle_workspace.html",
        context={
            "request": request,
            "workspace": workspace,
            "notice": notice,
            "error": error,
        },
    )
