from __future__ import annotations

from pydantic import Field

from app.dto.course_admin import (
    AdminLibraryContextDTO,
    AdminRoleScopeContextDTO,
    CohortOperationalDTO,
    CourseOperationalContextDTO,
    PublishTargetsPreviewDTO,
)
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


class SurfaceStateDTO(DTOModel):
    availability_state: str = "available"
    availability_reason: str | None = None
    empty_state_code: str | None = None
    empty_state_message: str | None = None
    error_state_code: str | None = None
    error_state_message: str | None = None
    loading_hint: str | None = None
    review_block_reason: str | None = None
    publish_blockers: list[str] = []
    stale_flags: list[str] = []
    next_meaningful_action: str | None = None


class RoleHandoffDTO(DTOModel):
    label: str
    state: str
    detail: str
    next_action: str | None = None
    is_blocker: bool = False


class ProvenanceCardDTO(DTOModel):
    title: str
    status: str
    detail: str
    reference_id: str | None = None
    reference_kind: str | None = None
    derived_vs_manual: str | None = None
    action_hint: str | None = None


class ConfidenceMarkerDTO(DTOModel):
    label: str
    state: str
    detail: str
    reference_id: str | None = None
    low_trust_reason: str | None = None
    trust_blockers: list[str] = []
    is_blocker: bool = False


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
    lifecycle_summary: "PackageLifecycleSummaryDTO"
    surface_state: SurfaceStateDTO
    provenance_cards: list[ProvenanceCardDTO]
    confidence_markers: list[ConfidenceMarkerDTO]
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
    lifecycle_summary: "PackageLifecycleSummaryDTO"
    surface_state: SurfaceStateDTO
    provenance_cards: list[ProvenanceCardDTO]
    confidence_markers: list[ConfidenceMarkerDTO]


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
    lifecycle_summary: "PackageLifecycleSummaryDTO"
    surface_state: SurfaceStateDTO
    provenance_cards: list[ProvenanceCardDTO]
    confidence_markers: list[ConfidenceMarkerDTO]


class CourseWorkspaceCardDTO(DTOModel):
    course_id: str
    title: str
    status: str
    entry_label: str


class CohortWorkspaceCardDTO(DTOModel):
    cohort_id: str
    title: str
    status: str
    entry_label: str


class CourseAdminHomeDTO(DTOModel):
    actor_id: str
    courses: list[CourseWorkspaceCardDTO] = Field(default_factory=list)
    cohorts: list[CohortWorkspaceCardDTO] = Field(default_factory=list)
    role_scope: AdminRoleScopeContextDTO
    library_context: AdminLibraryContextDTO
    empty_state_title: str | None = None
    empty_state_detail: str | None = None


class CourseWorkspaceDTO(DTOModel):
    actor_id: str
    operational_context: CourseOperationalContextDTO
    publish_targets: list[PublishTargetsPreviewDTO] = Field(default_factory=list)
    surface_state: SurfaceStateDTO


class CohortWorkspaceDTO(DTOModel):
    actor_id: str
    cohort_context: CohortOperationalDTO
    surface_state: SurfaceStateDTO


class AdminLibraryWorkspaceDTO(DTOModel):
    actor_id: str
    library_context: AdminLibraryContextDTO
    role_scope: AdminRoleScopeContextDTO
    surface_state: SurfaceStateDTO


class PackageLifecycleSummaryDTO(DTOModel):
    package_id: str
    package_status: str
    review_state: str
    current_version_id: str | None = None
    latest_review_bundle_id: str | None = None
    latest_review_bundle_status: str | None = None
    latest_review_assigned_to: str | None = None
    latest_review_decision: str | None = None
    published_assignments_count: int = 0
    latest_assignment_id: str | None = None
    learners_with_state: int = 0
    active_learners: int = 0
    rejected_progress_updates: int = 0
    teacher_to_reviewer_status: str
    reviewer_to_publish_status: str
    teacher_to_student_status: str
    student_to_teacher_status: str
    role_handoffs: list[RoleHandoffDTO] = []
    last_reviewed_version: str | None = None
    latest_decision_at: str | None = None
    latest_decision_actor: str | None = None
    artifact_version_ref: str | None = None
    source_document_ref: str | None = None
    review_decision_ref: str | None = None
    audit_event_refs: list[str] = []
    publish_readiness: str
    assignment_reach_snapshot: str
    learner_activity_snapshot: str
    feedback_loop_status: str
    operational_warnings: list[str] = []
    freshness_state: str
    stale_dependencies: list[str] = []
    low_trust_reason: str | None = None
    trust_blockers: list[str] = []
    provenance_cards: list[ProvenanceCardDTO] = []
    confidence_markers: list[ConfidenceMarkerDTO] = []


StudentReadingWorkspaceDTO.model_rebuild()
TeacherPackageWorkspaceDTO.model_rebuild()
ReviewerBundleWorkspaceDTO.model_rebuild()
