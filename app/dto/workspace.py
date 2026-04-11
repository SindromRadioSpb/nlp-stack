from __future__ import annotations

from app.dto.common import DTOModel
from app.dto.content import (
    ContentPackageDTO,
    PackageAuthoringContextDTO,
    SourceDocumentDTO,
    TextUnitDTO,
)
from app.dto.learning import LearningEventDTO, LearningStateDTO, SRSCardDTO
from app.dto.review import ReviewBundleContextDTO, ReviewBundleDTO


class StudentPackageCardDTO(DTOModel):
    package: ContentPackageDTO
    completion_percent: float | None = None
    next_recommended_action: str | None = None
    current_text_unit_id: str | None = None
    last_seen_at: str | None = None
    entry_label: str
    is_continue: bool = False


class StudentHomeDTO(DTOModel):
    learner_id: str
    continue_package_id: str | None = None
    packages: list[StudentPackageCardDTO]
    due_srs_cards: list[SRSCardDTO]
    empty_state_title: str | None = None
    empty_state_detail: str | None = None


class StudentReadingUnitDTO(DTOModel):
    unit: TextUnitDTO
    is_active: bool
    is_completed: bool


class StudentReadingWorkspaceDTO(DTOModel):
    learner_id: str
    package: ContentPackageDTO
    units: list[StudentReadingUnitDTO]
    active_unit: TextUnitDTO | None = None
    current_state: LearningStateDTO | None = None
    recent_events: list[LearningEventDTO]
    due_srs_cards: list[SRSCardDTO]
    progress_percent: float
    next_action: str
    completion_label: str
    review_visibility: str
    empty_state_title: str | None = None
    empty_state_detail: str | None = None


class TeacherPackageCardDTO(DTOModel):
    package: ContentPackageDTO
    entry_label: str


class TeacherWorkspaceHomeDTO(DTOModel):
    teacher_id: str
    source_documents: list[SourceDocumentDTO]
    packages: list[TeacherPackageCardDTO]
    empty_state_title: str | None = None
    empty_state_detail: str | None = None


class TeacherPackageWorkspaceDTO(DTOModel):
    teacher_id: str
    authoring_context: PackageAuthoringContextDTO
    approved_glossary_entries_count: int
    text_units_count: int
    publish_blockers: list[str]


class ReviewerBundleCardDTO(DTOModel):
    bundle: ReviewBundleDTO
    entry_label: str
    latest_decision: str | None = None


class ReviewerWorkspaceHomeDTO(DTOModel):
    reviewer_id: str
    assigned_bundles: list[ReviewerBundleCardDTO]
    empty_state_title: str | None = None
    empty_state_detail: str | None = None


class ReviewerBundleWorkspaceDTO(DTOModel):
    reviewer_id: str
    context: ReviewBundleContextDTO
    decision_consequence_preview: dict[str, str]
