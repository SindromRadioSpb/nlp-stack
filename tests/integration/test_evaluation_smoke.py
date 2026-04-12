from __future__ import annotations

import pytest

from scripts.run_eval_suite import run_suite


@pytest.mark.asyncio
async def test_current_mainline_evaluation_smoke_runs() -> None:
    payload = await run_suite("current_mainline")
    assert payload["run_id"].startswith("ev-")
    assert "retrieval_current_mainline" in payload["metrics"]
    assert "workspace_current_mainline" in payload["metrics"]
