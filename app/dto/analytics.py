from __future__ import annotations

from app.dto.common import DTOModel


class PackageLearningAnalyticsDTO(DTOModel):
    package_id: str
    metric_version: str
    progress_completion_rate: float
    learners_with_state: int
    active_learners: int
    event_counts: dict[str, int]
    recommended_action_frequency: dict[str, int]
    last_recommended_action_by_learner: dict[str, str]
    recommended_action_changes: int
    rejected_progress_updates: int
    authoritative_sources: list[str]
