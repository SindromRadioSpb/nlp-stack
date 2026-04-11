from __future__ import annotations

from app.dto.common import DTOModel


class LearningStateDTO(DTOModel):
    learner_id: str
    package_id: str
    current_text_unit_id: str | None = None
    completion_percent: float
    weak_spots_json: list
    next_recommended_action: str | None = None
    last_seen_at: str | None = None
