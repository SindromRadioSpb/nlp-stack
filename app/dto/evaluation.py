from __future__ import annotations

from pydantic import Field

from app.dto.common import DTOModel


class EvaluationRunDTO(DTOModel):
    evaluation_run_id: str
    suite_name: str
    target_component: str
    dataset_manifest: str
    status: str
    metrics: dict = Field(default_factory=dict)
    report_artifact_path: str | None = None
    trace_ids: list[str] = Field(default_factory=list)
    commit_ref: str | None = None
    build_ref: str | None = None
    summary: dict = Field(default_factory=dict)


class EvaluationRunRequestDTO(DTOModel):
    suite_name: str
    target_component: str
    dataset_manifest: str
    actor_id: str | None = None
    commit_ref: str | None = None
    build_ref: str | None = None
