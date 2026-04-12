from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel

from app.container import get_container
from app.dto.evaluation import EvaluationRunDTO
from app.services.evaluation_service import EvaluationService


router = APIRouter()


class RunEvaluationRequest(BaseModel):
    suite_name: str
    target_component: str
    dataset_manifest: str
    metrics: dict
    report_dir: str = "artifacts/eval"
    trace_ids: list[str] = []
    commit_ref: str | None = None
    build_ref: str | None = None


def get_service() -> EvaluationService:
    return get_container().evaluation_service()


@router.post("/run-suite", response_model=EvaluationRunDTO)
async def run_evaluation_suite(
    request: RunEvaluationRequest,
    service: EvaluationService = Depends(get_service),
) -> EvaluationRunDTO:
    return await service.run_suite(
        suite_name=request.suite_name,
        target_component=request.target_component,
        dataset_manifest=request.dataset_manifest,
        metrics=request.metrics,
        report_dir=request.report_dir,
        trace_ids=request.trace_ids,
        commit_ref=request.commit_ref,
        build_ref=request.build_ref,
    )


@router.get("/runs", response_model=list[EvaluationRunDTO])
async def list_evaluation_runs(
    limit: int = Query(default=100, ge=1, le=500),
    service: EvaluationService = Depends(get_service),
) -> list[EvaluationRunDTO]:
    return await service.list_runs(limit=limit)


@router.get("/runs/{evaluation_run_id}", response_model=EvaluationRunDTO)
async def get_evaluation_run(
    evaluation_run_id: str,
    service: EvaluationService = Depends(get_service),
) -> EvaluationRunDTO:
    row = await service.get_run(evaluation_run_id=evaluation_run_id)
    if row is None:
        raise HTTPException(status_code=404, detail="Evaluation run not found.")
    return row
