from __future__ import annotations

import argparse
import asyncio
import json
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[1]))

from app.config import reload_settings
from app.container import get_container, reset_container
from app.services.evaluation_service import EvaluationService
from eval.metrics.hebrew_runtime_stub import future_hebrew_runtime_metrics
from eval.metrics.retrieval import evaluate_retrieval_golds
from eval.metrics.review import evaluate_review_golds
from eval.metrics.workspace import evaluate_workspace_golds
from scripts.seed_search_manual_qa import seed_search_entities


async def run_suite(suite_name: str) -> dict:
    reload_settings()
    reset_container()
    try:
        await seed_search_entities()
        container = get_container()
        evaluation_service: EvaluationService = container.evaluation_service()

        suite_map = {
            "retrieval_current_mainline": (
                "search_boundary",
                "eval/manifests/retrieval_current_mainline.yaml",
                lambda: evaluate_retrieval_golds(
                    search_service=container.search_service(),
                    gold_path="eval/goldens/retrieval/current_mainline.jsonl",
                ),
            ),
            "workspace_current_mainline": (
                "role_workspaces",
                "eval/manifests/workspace_current_mainline.yaml",
                lambda: evaluate_workspace_golds(
                    student_workspace_service=container.student_workspace_service(),
                    teacher_workspace_service=container.teacher_workspace_service(),
                    gold_path="eval/goldens/workspace/current_mainline.jsonl",
                ),
            ),
            "review_publish_current_mainline": (
                "governance_spine",
                "eval/manifests/review_publish_current_mainline.yaml",
                lambda: evaluate_review_golds(
                    reviewer_workspace_service=container.reviewer_workspace_service(),
                    gold_path="eval/goldens/review_publish/current_mainline.jsonl",
                ),
            ),
        }

        if suite_name == "current_mainline":
            results = {}
            trace_ids: list[str] = []
            for nested in (
                "retrieval_current_mainline",
                "workspace_current_mainline",
                "review_publish_current_mainline",
            ):
                payload = await run_suite(nested)
                results[nested] = payload["metrics"]
                trace_ids.extend(payload.get("trace_ids", []))
            results["future_hebrew_runtime_stub"] = future_hebrew_runtime_metrics()
            run = await evaluation_service.run_suite(
                suite_name="current_mainline",
                target_component="trustworthy_shell_workspace_baseline",
                dataset_manifest="eval/manifests/retrieval_current_mainline.yaml",
                metrics=results,
                report_dir="artifacts/eval",
                trace_ids=trace_ids,
            )
            return {
                "run_id": run.evaluation_run_id,
                "metrics": run.metrics,
                "trace_ids": trace_ids,
            }

        target_component, manifest_path, evaluator = suite_map[suite_name]
        metrics = await evaluator()
        trace_ids = metrics.pop("trace_ids", [])
        run = await evaluation_service.run_suite(
            suite_name=suite_name,
            target_component=target_component,
            dataset_manifest=manifest_path,
            metrics=metrics,
            report_dir="artifacts/eval",
            trace_ids=trace_ids,
        )
        return {
            "run_id": run.evaluation_run_id,
            "metrics": run.metrics,
            "trace_ids": trace_ids,
        }
    finally:
        await get_container().engine().dispose()
        reset_container()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--suite",
        default="current_mainline",
        choices=[
            "current_mainline",
            "retrieval_current_mainline",
            "workspace_current_mainline",
            "review_publish_current_mainline",
        ],
    )
    args = parser.parse_args()
    payload = asyncio.run(run_suite(args.suite))
    print(json.dumps(payload, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
