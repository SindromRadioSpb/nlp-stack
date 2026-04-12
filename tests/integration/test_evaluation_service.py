from __future__ import annotations

import pytest

from app.container import get_container
from scripts.seed_search_manual_qa import seed_search_entities


@pytest.mark.asyncio
async def test_evaluation_service_creates_queryable_run(api_client) -> None:
    await seed_search_entities()
    service = get_container().evaluation_service()
    run = await service.run_suite(
        suite_name="workspace_current_mainline",
        target_component="role_workspaces",
        dataset_manifest="eval/manifests/workspace_current_mainline.yaml",
        metrics={"blocked_missing_distinction_correctness": 1.0},
        report_dir="artifacts/eval",
    )
    assert run.status == "completed"
    fetched = await service.get_run(evaluation_run_id=run.evaluation_run_id)
    assert fetched is not None
    assert fetched.metrics["blocked_missing_distinction_correctness"] == 1.0
