from __future__ import annotations

import json
from pathlib import Path

from app.services.search_service import SearchService


async def evaluate_retrieval_golds(
    *,
    search_service: SearchService,
    gold_path: str,
) -> dict:
    records = [
        json.loads(line)
        for line in Path(gold_path).read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    correct = 0
    trace_ids: list[str] = []
    for record in records:
        result = await search_service.search(
            actor_id=record["actor_id"],
            query=record["query"],
        )
        trace_ids.append(result.trace_id)
        top = result.results[0] if result.results else None
        if (
            top is not None
            and top.object_id == record["expected_top_object_id"]
            and top.object_type == record["expected_object_type"]
        ):
            correct += 1
    total = len(records)
    return {
        "precision_at_1": round(correct / total, 4) if total else 0.0,
        "total_cases": total,
        "passed_cases": correct,
        "trace_ids": trace_ids,
    }
