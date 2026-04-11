from __future__ import annotations

from app.dto.common import DTOModel


class AssignmentDTO(DTOModel):
    assignment_id: str
    package_id: str
    package_version_id: str
    cohort_id: str
    title: str
    due_at: str | None = None
    visibility_mode: str
    status: str
    grading_mode: str
    created_by: str


class SubmissionDTO(DTOModel):
    submission_id: str
    assignment_id: str
    learner_id: str
    submission_payload: dict
    submission_status: str
    graded_score: float | None = None
