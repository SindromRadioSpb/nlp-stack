from __future__ import annotations

import pytest
from httpx import AsyncClient

from scripts.seed_search_manual_qa import seed_search_entities


@pytest.mark.asyncio
async def test_evaluation_api_runs_and_lists_ledger(api_client: AsyncClient) -> None:
    await seed_search_entities()
    run_response = await api_client.post(
        "/api/v1/evaluation/run-suite",
        json={
            "suite_name": "retrieval_current_mainline",
            "target_component": "search_boundary",
            "dataset_manifest": "eval/manifests/retrieval_current_mainline.yaml",
            "metrics": {"precision_at_1": 1.0},
            "report_dir": "artifacts/eval",
            "trace_ids": ["rt-demo"],
        },
    )
    assert run_response.status_code == 200
    run = run_response.json()

    list_response = await api_client.get("/api/v1/evaluation/runs")
    assert list_response.status_code == 200
    assert any(
        item["evaluation_run_id"] == run["evaluation_run_id"]
        for item in list_response.json()
    )

    detail_response = await api_client.get(
        f"/api/v1/evaluation/runs/{run['evaluation_run_id']}"
    )
    assert detail_response.status_code == 200
    assert detail_response.json()["suite_name"] == "retrieval_current_mainline"
