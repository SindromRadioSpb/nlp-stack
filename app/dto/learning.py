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


class LearningEventDTO(DTOModel):
    learning_event_id: str
    learner_id: str
    package_id: str | None = None
    event_type: str
    event_payload: dict


class SRSCardDTO(DTOModel):
    srs_card_id: str
    learner_id: str
    source_ref_type: str
    source_ref_id: str
    review_stage: int
    due_at: str
    ease_factor: float
    lapse_count: int
