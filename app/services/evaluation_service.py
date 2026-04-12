from __future__ import annotations

import json
from pathlib import Path
from uuid import uuid4

from app.dto.evaluation import EvaluationRunDTO
from infra.db.repositories.evaluation_repository import EvaluationRepository
from infra.db.session import AsyncSessionFactory
from infra.db.unit_of_work import SQLAlchemyUnitOfWork


class EvaluationService:
    def __init__(self, session_factory: AsyncSessionFactory) -> None:
        self._session_factory = session_factory

    async def create_run(
        self,
        *,
        suite_name: str,
        target_component: str,
        dataset_manifest: str,
        metrics: dict | None = None,
        report_artifact_path: str | None = None,
        trace_ids: list[str] | None = None,
        commit_ref: str | None = None,
        build_ref: str | None = None,
    ) -> EvaluationRunDTO:
        async with SQLAlchemyUnitOfWork(self._session_factory) as uow:
            repo = EvaluationRepository(uow.session)
            summary = {
                "target_component": target_component,
                "dataset_manifest": dataset_manifest,
                "metrics": metrics or {},
                "report_artifact_path": report_artifact_path,
                "trace_ids": trace_ids or [],
                "commit_ref": commit_ref,
                "build_ref": build_ref,
            }
            row = await repo.create(
                evaluation_run_id=f"ev-{uuid4().hex[:12]}",
                eval_suite=suite_name,
                status="completed" if metrics is not None else "pending",
                summary_json=summary,
            )
            await uow.commit()
            return self._to_dto(row)

    async def list_runs(self, *, limit: int = 100) -> list[EvaluationRunDTO]:
        async with SQLAlchemyUnitOfWork(self._session_factory) as uow:
            repo = EvaluationRepository(uow.session)
            rows = await repo.list_recent(limit=limit)
            return [self._to_dto(item) for item in rows]

    async def get_run(self, *, evaluation_run_id: str) -> EvaluationRunDTO | None:
        async with SQLAlchemyUnitOfWork(self._session_factory) as uow:
            repo = EvaluationRepository(uow.session)
            row = await repo.get_by_id(evaluation_run_id)
            return None if row is None else self._to_dto(row)

    async def run_suite(
        self,
        *,
        suite_name: str,
        target_component: str,
        dataset_manifest: str,
        metrics: dict,
        report_dir: str,
        trace_ids: list[str] | None = None,
        commit_ref: str | None = None,
        build_ref: str | None = None,
    ) -> EvaluationRunDTO:
        artifact_dir = Path(report_dir)
        artifact_dir.mkdir(parents=True, exist_ok=True)
        artifact_path = artifact_dir / f"{suite_name}.json"
        artifact_payload = {
            "suite_name": suite_name,
            "target_component": target_component,
            "dataset_manifest": dataset_manifest,
            "metrics": metrics,
            "trace_ids": trace_ids or [],
            "commit_ref": commit_ref,
            "build_ref": build_ref,
        }
        artifact_path.write_text(
            json.dumps(artifact_payload, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        return await self.create_run(
            suite_name=suite_name,
            target_component=target_component,
            dataset_manifest=dataset_manifest,
            metrics=metrics,
            report_artifact_path=str(artifact_path),
            trace_ids=trace_ids or [],
            commit_ref=commit_ref,
            build_ref=build_ref,
        )

    @staticmethod
    def _to_dto(row) -> EvaluationRunDTO:
        summary = row.summary_json or {}
        return EvaluationRunDTO(
            evaluation_run_id=row.evaluation_run_id,
            suite_name=row.eval_suite,
            target_component=summary.get("target_component", "current_mainline"),
            dataset_manifest=summary.get("dataset_manifest", ""),
            status=row.status,
            metrics=summary.get("metrics", {}),
            report_artifact_path=summary.get("report_artifact_path"),
            trace_ids=summary.get("trace_ids", []),
            commit_ref=summary.get("commit_ref"),
            build_ref=summary.get("build_ref"),
            summary=summary,
        )
