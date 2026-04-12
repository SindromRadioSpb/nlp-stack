from __future__ import annotations

from pydantic import Field

from app.dto.common import DTOModel


class LessonRefDTO(DTOModel):
    lesson_id: str
    module_id: str
    title: str
    lesson_type: str
    source_mode: str
    publication_status: str
    current_version_id: str | None = None


class ModuleRefDTO(DTOModel):
    module_id: str
    course_id: str
    title: str
    order_index: int
    target_levels: list
    target_skills: list
    status: str
    lessons: list[LessonRefDTO] = Field(default_factory=list)


class CohortRefDTO(DTOModel):
    cohort_id: str
    course_id: str
    title: str
    status: str


class CourseRefDTO(DTOModel):
    course_id: str
    organization_id: str | None = None
    title: str
    description: str | None = None
    owner_user_id: str | None = None
    status: str


class CohortMemberDTO(DTOModel):
    cohort_member_id: str
    cohort_id: str
    learner_id: str
    learner_display_name: str | None = None
    learner_email: str | None = None


class CohortOperationalDTO(DTOModel):
    cohort: CohortRefDTO
    members: list[CohortMemberDTO] = Field(default_factory=list)
    assignment_count: int = 0
    published_assignment_count: int = 0
    learner_state_count: int = 0
    active_learner_count: int = 0
    operational_warnings: list[str] = Field(default_factory=list)
    next_meaningful_action: str | None = None


class CourseOperationalContextDTO(DTOModel):
    course: CourseRefDTO
    modules: list[ModuleRefDTO] = Field(default_factory=list)
    cohorts: list[CohortOperationalDTO] = Field(default_factory=list)
    content_package_count: int = 0
    published_package_count: int = 0
    pending_review_package_count: int = 0
    assignment_count: int = 0
    published_assignment_count: int = 0
    package_reuse_count: int = 0
    learner_state_count: int = 0
    active_learner_count: int = 0
    operational_warnings: list[str] = Field(default_factory=list)
    next_meaningful_action: str | None = None


class PublishTargetDTO(DTOModel):
    cohort_id: str
    cohort_title: str
    member_count: int
    assignment_count: int
    can_publish: bool
    blockers: list[str] = Field(default_factory=list)


class PublishTargetsPreviewDTO(DTOModel):
    course_id: str
    package_id: str
    package_status: str
    review_state: str
    targets: list[PublishTargetDTO] = Field(default_factory=list)
    publish_blockers: list[str] = Field(default_factory=list)
    next_meaningful_action: str | None = None


class LibraryDocumentDTO(DTOModel):
    document_id: str
    title: str
    ingestion_status: str
    created_by: str
    package_count: int = 0


class LibraryPackageDTO(DTOModel):
    package_id: str
    lesson_id: str | None = None
    target_level: str
    status: str
    review_state: str
    created_by: str


class AdminLibraryContextDTO(DTOModel):
    organization_id: str | None = None
    actor_id: str
    courses: list[CourseRefDTO] = Field(default_factory=list)
    source_documents: list[LibraryDocumentDTO] = Field(default_factory=list)
    packages: list[LibraryPackageDTO] = Field(default_factory=list)
    operational_warnings: list[str] = Field(default_factory=list)
    next_meaningful_action: str | None = None


class AdminRoleScopeContextDTO(DTOModel):
    actor_id: str
    organization_id: str | None = None
    owned_course_ids: list[str] = Field(default_factory=list)
    managed_cohort_ids: list[str] = Field(default_factory=list)
    created_package_ids: list[str] = Field(default_factory=list)
    assigned_review_bundle_ids: list[str] = Field(default_factory=list)
    learner_membership_cohort_ids: list[str] = Field(default_factory=list)
    operational_notes: list[str] = Field(default_factory=list)
