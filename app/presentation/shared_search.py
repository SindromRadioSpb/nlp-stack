from __future__ import annotations

from pathlib import Path

from fastapi import APIRouter, Depends, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

from app.container import get_container
from app.services.search_service import SearchService


router = APIRouter()
templates = Jinja2Templates(
    directory=str(Path(__file__).resolve().parents[1] / "templates")
)


def get_service() -> SearchService:
    return get_container().search_service()


@router.get("/workspace/search/{actor_id}", response_class=HTMLResponse)
async def shared_search(
    request: Request,
    actor_id: str,
    q: str | None = None,
    service: SearchService = Depends(get_service),
) -> HTMLResponse:
    response = None
    if q is not None:
        response = await service.search(actor_id=actor_id, query=q)
    return templates.TemplateResponse(
        request=request,
        name="shared_search_results.html",
        context={
            "request": request,
            "actor_id": actor_id,
            "query": q,
            "response": response,
        },
    )
