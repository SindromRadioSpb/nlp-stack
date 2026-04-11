from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel

from api.v1.dependencies import ensure_actor_match, require_actor_id
from app.container import get_container
from app.dto.review import DiffResultDTO, ReviewBundleContextDTO, ReviewBundleDTO
from app.services.review_service import ReviewService


router = APIRouter()


class CreateReviewBundleRequest(BaseModel):
    artifact_type: str
    artifact_id: str
    queue_type: str
    severity: str
    created_by: str


class AssignRequest(BaseModel):
    reviewer_id: str


class DecisionRequest(BaseModel):
    reviewer_id: str
    decision: str
    comment: str | None = None


class CompareRequest(BaseModel):
    artifact_type: str
    left_version_id: str
    right_version_id: str


def get_service() -> ReviewService:
    return get_container().review_service()


@router.post("/bundles", response_model=ReviewBundleDTO)
async def create_review_bundle(
    request: CreateReviewBundleRequest,
    actor_id: str = Depends(require_actor_id),
    service: ReviewService = Depends(get_service),
) -> ReviewBundleDTO:
    ensure_actor_match(actor_id, request.created_by)
    return await service.create_review_bundle(
        artifact_type=request.artifact_type,
        artifact_id=request.artifact_id,
        queue_type=request.queue_type,
        severity=request.severity,
        created_by=request.created_by,
    )


@router.get("/inbox", response_model=list[ReviewBundleDTO])
async def get_review_inbox(
    queue_type: str = Query(""),
    status: str = Query("open"),
    limit: int = Query(50, ge=1, le=200),
    service: ReviewService = Depends(get_service),
) -> list[ReviewBundleDTO]:
    return await service.get_inbox(
        queue_type=queue_type or None, status=status, limit=limit
    )


@router.post("/bundles/{bundle_id}/assign", response_model=ReviewBundleDTO)
async def assign_bundle(
    bundle_id: str,
    request: AssignRequest,
    actor_id: str = Depends(require_actor_id),
    service: ReviewService = Depends(get_service),
) -> ReviewBundleDTO:
    try:
        return await service.assign_bundle(
            bundle_id,
            request.reviewer_id,
            assigned_by=actor_id,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post("/bundles/{bundle_id}/decision", response_model=ReviewBundleDTO)
async def submit_decision(
    bundle_id: str,
    request: DecisionRequest,
    actor_id: str = Depends(require_actor_id),
    service: ReviewService = Depends(get_service),
) -> ReviewBundleDTO:
    ensure_actor_match(actor_id, request.reviewer_id)
    try:
        return await service.submit_decision(
            bundle_id,
            reviewer_id=request.reviewer_id,
            decision=request.decision,
            comment=request.comment,
        )
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.get("/bundles/{bundle_id}/context", response_model=ReviewBundleContextDTO)
async def get_bundle_context(
    bundle_id: str,
    _: str = Depends(require_actor_id),
    service: ReviewService = Depends(get_service),
) -> ReviewBundleContextDTO:
    try:
        return await service.get_bundle_context(bundle_id=bundle_id)
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.post("/diff", response_model=DiffResultDTO)
async def compare_versions(
    request: CompareRequest,
    service: ReviewService = Depends(get_service),
) -> DiffResultDTO:
    try:
        return await service.get_diff(
            artifact_type=request.artifact_type,
            left_version_id=request.left_version_id,
            right_version_id=request.right_version_id,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
