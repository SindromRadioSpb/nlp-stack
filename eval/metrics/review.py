from __future__ import annotations

import json
from pathlib import Path

from app.services.reviewer_workspace_service import ReviewerWorkspaceService


async def evaluate_review_golds(
    *,
    reviewer_workspace_service: ReviewerWorkspaceService,
    gold_path: str,
) -> dict:
    records = [
        json.loads(line)
        for line in Path(gold_path).read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    passed = 0
    for record in records:
        workspace = await reviewer_workspace_service.get_bundle_workspace(
            reviewer_id=record["reviewer_id"],
            bundle_id=record["bundle_id"],
        )
        if (
            record.get("expected_status")
            and workspace.context.bundle.status == record["expected_status"]
        ):
            passed += 1
            continue
        if record.get("expected_warning"):
            labels = {item.label for item in workspace.confidence_markers}
            if record["expected_warning"] in labels:
                passed += 1
    total = len(records)
    return {
        "publish_review_gate_integrity": round(passed / total, 4) if total else 0.0,
        "total_cases": total,
        "passed_cases": passed,
    }
