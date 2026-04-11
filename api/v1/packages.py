from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel

from api.v1.dependencies import ensure_actor_match, require_actor_id
from app.container import get_container
from app.dto.content import ContentPackageDTO, PackageAuthoringContextDTO
from app.services.content_package_service import ContentPackageService


router = APIRouter()


class CreatePackageRequest(BaseModel):
    lesson_id: str | None = None
    source_document_id: str
    package_kind: str
    target_level: str
    created_by: str


class AdaptRequest(BaseModel):
    target_level: str


def get_service() -> ContentPackageService:
    return get_container().content_package_service()


@router.post("/", response_model=ContentPackageDTO)
async def create_package(
    request: CreatePackageRequest,
    actor_id: str = Depends(require_actor_id),
    service: ContentPackageService = Depends(get_service),
) -> ContentPackageDTO:
    ensure_actor_match(actor_id, request.created_by)
    try:
        return await service.create_package_from_document(
            lesson_id=request.lesson_id,
            source_document_id=request.source_document_id,
            package_kind=request.package_kind,
            target_level=request.target_level,
            created_by=request.created_by,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.get("/", response_model=list[ContentPackageDTO])
async def list_packages(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    status: str | None = Query(default=None),
    service: ContentPackageService = Depends(get_service),
) -> list[ContentPackageDTO]:
    return await service.list_packages(skip=skip, limit=limit, status=status)


@router.get("/{package_id}", response_model=ContentPackageDTO)
async def get_package(
    package_id: str,
    service: ContentPackageService = Depends(get_service),
) -> ContentPackageDTO:
    pkg = await service.get_by_id(package_id)
    if pkg is None:
        raise HTTPException(status_code=404, detail="Package not found.")
    return pkg


@router.post("/{package_id}/adapt", response_model=ContentPackageDTO)
async def adapt_package(
    package_id: str,
    request: AdaptRequest,
    actor_id: str = Depends(require_actor_id),
    service: ContentPackageService = Depends(get_service),
) -> ContentPackageDTO:
    try:
        return await service.adapt_to_level(
            package_id,
            request.target_level,
            actor_id=actor_id,
        )
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.get(
    "/{package_id}/authoring-context", response_model=PackageAuthoringContextDTO
)
async def get_authoring_context(
    package_id: str,
    actor_id: str = Depends(require_actor_id),
    service: ContentPackageService = Depends(get_service),
) -> PackageAuthoringContextDTO:
    try:
        return await service.get_authoring_context(
            package_id=package_id,
            actor_id=actor_id,
        )
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail=str(exc)) from exc
