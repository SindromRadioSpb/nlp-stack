from __future__ import annotations

from dependency_injector import containers, providers

from app.config import get_settings
from app.services import (
    AdminOpsService,
    AssignmentService,
    AnalyticsService,
    CohortService,
    ContentPackageService,
    CourseAdminWorkspaceService,
    CourseService,
    EvaluationService,
    GlossaryService,
    LearningStateService,
    PackageLifecycleService,
    ReviewService,
    ReviewerWorkspaceService,
    SearchService,
    StudentWorkspaceService,
    TeacherWorkspaceService,
)
from infra.db.session import build_async_engine, build_async_session_factory


class Container(containers.DeclarativeContainer):
    wiring_config = containers.WiringConfiguration(
        modules=[
            "api.v1.assignments",
            "api.v1.admin",
            "api.v1.analytics",
            "api.v1.cohorts",
            "api.v1.courses",
            "api.v1.evaluation",
            "api.v1.glossary",
            "api.v1.health",
            "api.v1.packages",
            "api.v1.readings",
            "api.v1.review",
            "api.v1.search",
            "app.presentation.course_admin_workspace",
            "app.presentation.reviewer_workspace",
            "app.presentation.shared_search",
            "app.presentation.student_workspace",
            "app.presentation.teacher_workspace",
        ]
    )

    settings = providers.Callable(get_settings)
    engine = providers.Singleton(build_async_engine, settings=settings)
    session_factory = providers.Singleton(build_async_session_factory, engine=engine)

    content_package_service = providers.Factory(
        ContentPackageService,
        session_factory=session_factory,
    )
    glossary_service = providers.Factory(
        GlossaryService,
        session_factory=session_factory,
    )
    review_service = providers.Factory(
        ReviewService,
        session_factory=session_factory,
    )
    assignment_service = providers.Factory(
        AssignmentService,
        session_factory=session_factory,
    )
    course_service = providers.Factory(
        CourseService,
        session_factory=session_factory,
    )
    cohort_service = providers.Factory(
        CohortService,
        session_factory=session_factory,
    )
    admin_ops_service = providers.Factory(
        AdminOpsService,
        session_factory=session_factory,
    )
    evaluation_service = providers.Factory(
        EvaluationService,
        session_factory=session_factory,
    )
    analytics_service = providers.Factory(
        AnalyticsService,
        session_factory=session_factory,
    )
    learning_state_service = providers.Factory(
        LearningStateService,
        session_factory=session_factory,
    )
    package_lifecycle_service = providers.Factory(
        PackageLifecycleService,
        session_factory=session_factory,
        analytics_service=analytics_service,
    )
    student_workspace_service = providers.Factory(
        StudentWorkspaceService,
        content_package_service=content_package_service,
        learning_state_service=learning_state_service,
        package_lifecycle_service=package_lifecycle_service,
    )
    teacher_workspace_service = providers.Factory(
        TeacherWorkspaceService,
        session_factory=session_factory,
        content_package_service=content_package_service,
        glossary_service=glossary_service,
        package_lifecycle_service=package_lifecycle_service,
    )
    reviewer_workspace_service = providers.Factory(
        ReviewerWorkspaceService,
        session_factory=session_factory,
        review_service=review_service,
        package_lifecycle_service=package_lifecycle_service,
    )
    search_service = providers.Factory(
        SearchService,
        session_factory=session_factory,
    )
    course_admin_workspace_service = providers.Factory(
        CourseAdminWorkspaceService,
        course_service=course_service,
        cohort_service=cohort_service,
        admin_ops_service=admin_ops_service,
    )


_container: Container | None = None


def get_container() -> Container:
    global _container
    if _container is None:
        _container = Container()
    return _container


def reset_container() -> None:
    global _container
    if _container is not None:
        _container.unwire()
    _container = None
