from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException

from api.v1.dependencies import require_actor_id
from app.container import get_container
from app.dto.analytics import PackageLearningAnalyticsDTO
from app.services.analytics_service import AnalyticsService


router = APIRouter()


def get_service() -> AnalyticsService:
    return get_container().analytics_service()


@router.get(
    "/packages/{package_id}/learning",
    response_model=PackageLearningAnalyticsDTO,
)
async def get_package_learning_analytics(
    package_id: str,
    _: str = Depends(require_actor_id),
    service: AnalyticsService = Depends(get_service),
) -> PackageLearningAnalyticsDTO:
    try:
        return await service.get_package_learning_analytics(package_id=package_id)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
