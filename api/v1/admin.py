from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException

from api.v1.dependencies import require_actor_id
from app.container import get_container
from app.dto.course_admin import AdminLibraryContextDTO, AdminRoleScopeContextDTO
from app.services.admin_ops_service import AdminOpsService


router = APIRouter()


def get_service() -> AdminOpsService:
    return get_container().admin_ops_service()


@router.get("/library-context", response_model=AdminLibraryContextDTO)
async def get_library_context(
    actor_id: str = Depends(require_actor_id),
    service: AdminOpsService = Depends(get_service),
) -> AdminLibraryContextDTO:
    try:
        return await service.get_library_context(actor_id=actor_id)
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.get("/role-scope-context", response_model=AdminRoleScopeContextDTO)
async def get_role_scope_context(
    actor_id: str = Depends(require_actor_id),
    service: AdminOpsService = Depends(get_service),
) -> AdminRoleScopeContextDTO:
    try:
        return await service.get_role_scope_context(actor_id=actor_id)
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
