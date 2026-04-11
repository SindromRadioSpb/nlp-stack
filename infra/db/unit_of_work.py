from __future__ import annotations

from collections.abc import Callable

from sqlalchemy.ext.asyncio import AsyncSession

from infra.db.repositories import (
    ArtifactVersionRepository,
    AssignmentRepository,
    AuditEventRepository,
    CohortMemberRepository,
    CohortRepository,
    ContentPackageRepository,
    CourseRepository,
    DocumentSegmentRepository,
    ExerciseItemRepository,
    ExerciseSetRepository,
    GlossaryEntryRepository,
    GlossaryScopeRepository,
    LearningEventRepository,
    LearningStateRepository,
    LemmaRepository,
    ModuleRepository,
    OrganizationRepository,
    PhraseBankRepository,
    RetrievalTraceRepository,
    ReviewBundleRepository,
    ReviewCommentRepository,
    ReviewDecisionRepository,
    RoleRepository,
    SearchIndexJobRepository,
    SourceDocumentRepository,
    SRSCardRepository,
    SubmissionRepository,
    TermCandidateRepository,
    TextUnitRepository,
    TokenRepository,
    UserRepository,
    UserRoleRepository,
    LessonRepository,
)


class SQLAlchemyUnitOfWork:
    def __init__(self, session_factory: Callable[[], AsyncSession]) -> None:
        self.session_factory = session_factory
        self.session: AsyncSession | None = None

        self.organizations: OrganizationRepository
        self.users: UserRepository
        self.roles: RoleRepository
        self.user_roles: UserRoleRepository
        self.courses: CourseRepository
        self.modules: ModuleRepository
        self.lessons: LessonRepository
        self.cohorts: CohortRepository
        self.cohort_members: CohortMemberRepository
        self.source_documents: SourceDocumentRepository
        self.document_segments: DocumentSegmentRepository
        self.content_packages: ContentPackageRepository
        self.text_units: TextUnitRepository
        self.glossary_scopes: GlossaryScopeRepository
        self.glossary_entries: GlossaryEntryRepository
        self.phrase_bank: PhraseBankRepository
        self.term_candidates: TermCandidateRepository
        self.review_bundles: ReviewBundleRepository
        self.review_comments: ReviewCommentRepository
        self.review_decisions: ReviewDecisionRepository
        self.artifact_versions: ArtifactVersionRepository
        self.audit: AuditEventRepository
        self.exercise_sets: ExerciseSetRepository
        self.exercise_items: ExerciseItemRepository
        self.assignments: AssignmentRepository
        self.submissions: SubmissionRepository
        self.learning_states: LearningStateRepository
        self.learning_events: LearningEventRepository
        self.srs_cards: SRSCardRepository
        self.search_jobs: SearchIndexJobRepository
        self.search_traces: RetrievalTraceRepository
        self.lemmas: LemmaRepository
        self.lems: LemmaRepository
        self.tokens: TokenRepository

    async def __aenter__(self) -> SQLAlchemyUnitOfWork:
        self.session = self.session_factory()

        self.organizations = OrganizationRepository(self.session)
        self.users = UserRepository(self.session)
        self.roles = RoleRepository(self.session)
        self.user_roles = UserRoleRepository(self.session)

        self.courses = CourseRepository(self.session)
        self.modules = ModuleRepository(self.session)
        self.lessons = LessonRepository(self.session)
        self.cohorts = CohortRepository(self.session)
        self.cohort_members = CohortMemberRepository(self.session)

        self.source_documents = SourceDocumentRepository(self.session)
        self.document_segments = DocumentSegmentRepository(self.session)
        self.content_packages = ContentPackageRepository(self.session)
        self.text_units = TextUnitRepository(self.session)

        self.glossary_scopes = GlossaryScopeRepository(self.session)
        self.glossary_entries = GlossaryEntryRepository(self.session)
        self.phrase_bank = PhraseBankRepository(self.session)
        self.term_candidates = TermCandidateRepository(self.session)

        self.review_bundles = ReviewBundleRepository(self.session)
        self.review_comments = ReviewCommentRepository(self.session)
        self.review_decisions = ReviewDecisionRepository(self.session)
        self.artifact_versions = ArtifactVersionRepository(self.session)
        self.audit = AuditEventRepository(self.session)
        self.exercise_sets = ExerciseSetRepository(self.session)
        self.exercise_items = ExerciseItemRepository(self.session)

        self.assignments = AssignmentRepository(self.session)
        self.submissions = SubmissionRepository(self.session)

        self.learning_states = LearningStateRepository(self.session)
        self.learning_events = LearningEventRepository(self.session)
        self.srs_cards = SRSCardRepository(self.session)

        self.search_jobs = SearchIndexJobRepository(self.session)
        self.search_traces = RetrievalTraceRepository(self.session)

        self.lemmas = LemmaRepository(self.session)
        self.lems = self.lemmas
        self.tokens = TokenRepository(self.session)
        return self

    async def __aexit__(self, exc_type, exc, tb) -> None:
        if self.session is None:
            return
        try:
            if exc_type is not None:
                await self.rollback()
        finally:
            await self.session.close()
            self.session = None

    async def commit(self) -> None:
        if self.session is None:
            raise RuntimeError("UnitOfWork session is not initialized.")
        await self.session.commit()

    async def rollback(self) -> None:
        if self.session is None:
            return
        await self.session.rollback()
