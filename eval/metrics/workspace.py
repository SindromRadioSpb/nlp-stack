from __future__ import annotations

import json
from pathlib import Path

from app.services.student_workspace_service import (
    StudentWorkspaceAccessError,
    StudentWorkspaceService,
)
from app.services.teacher_workspace_service import TeacherWorkspaceService


async def evaluate_workspace_golds(
    *,
    student_workspace_service: StudentWorkspaceService,
    teacher_workspace_service: TeacherWorkspaceService,
    gold_path: str,
) -> dict:
    records = [
        json.loads(line)
        for line in Path(gold_path).read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    passed = 0
    for record in records:
        if record["surface"] == "student":
            try:
                await student_workspace_service.get_reading_workspace(
                    learner_id=record["actor_id"],
                    package_id=record["object_id"],
                )
            except StudentWorkspaceAccessError as exc:
                if exc.code == record["expected_code"]:
                    passed += 1
        elif record["surface"] == "teacher":
            workspace = await teacher_workspace_service.get_package_workspace(
                teacher_id=record["actor_id"],
                package_id=record["object_id"],
            )
            if (
                workspace.surface_state.next_meaningful_action
                == record["expected_next_action"]
            ):
                passed += 1
    total = len(records)
    return {
        "blocked_missing_distinction_correctness": round(passed / total, 4)
        if total
        else 0.0,
        "total_cases": total,
        "passed_cases": passed,
    }
