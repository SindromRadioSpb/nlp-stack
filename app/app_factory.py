from __future__ import annotations

from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from api.v1 import (
    admin,
    analytics,
    assignments,
    cohorts,
    courses,
    evaluation,
    glossary,
    health,
    packages,
    readings,
    review,
    search,
)
from app.presentation import (
    course_admin_workspace,
    reviewer_workspace,
    shared_search,
    student_workspace,
    teacher_workspace,
)
from api.v1.middleware import (
    generic_exception_handler,
    register_request_trace_middleware,
    validation_exception_handler,
)
from app.config import get_settings
from app.container import get_container
from infra.db.bootstrap import bootstrap_database


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings = get_settings()
    container = get_container()
    container.wire(
        modules=[
            health,
            analytics,
            readings,
            packages,
            evaluation,
            glossary,
            review,
            search,
            assignments,
            admin,
            cohorts,
            courses,
            course_admin_workspace,
            reviewer_workspace,
            shared_search,
            student_workspace,
            teacher_workspace,
        ]
    )
    if settings.database.is_sqlite and settings.app.auto_init_db:
        await bootstrap_database(settings=settings, engine=container.engine())
    try:
        yield
    finally:
        container.unwire()
        await container.engine().dispose()


def create_app() -> FastAPI:
    settings = get_settings()
    app_dir = Path(__file__).resolve().parent
    app = FastAPI(
        title=settings.app.name,
        version=settings.app.version,
        debug=settings.app.debug,
        docs_url="/docs",
        redoc_url="/redoc",
        openapi_url="/openapi.json",
        lifespan=lifespan,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.app.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    register_request_trace_middleware(app)

    app.add_exception_handler(RequestValidationError, validation_exception_handler)
    app.add_exception_handler(Exception, generic_exception_handler)
    app.mount("/static", StaticFiles(directory=app_dir / "static"), name="static")

    prefix = settings.app.api_prefix
    app.include_router(health.router, prefix=f"{prefix}/health", tags=["Health"])
    app.include_router(
        analytics.router, prefix=f"{prefix}/analytics", tags=["Analytics"]
    )
    app.include_router(readings.router, prefix=f"{prefix}/readings", tags=["Readings"])
    app.include_router(packages.router, prefix=f"{prefix}/packages", tags=["Packages"])
    app.include_router(
        evaluation.router, prefix=f"{prefix}/evaluation", tags=["Evaluation"]
    )
    app.include_router(glossary.router, prefix=f"{prefix}/glossary", tags=["Glossary"])
    app.include_router(review.router, prefix=f"{prefix}/review", tags=["Review"])
    app.include_router(search.router, prefix=f"{prefix}/search", tags=["Search"])
    app.include_router(
        assignments.router, prefix=f"{prefix}/assignments", tags=["Assignments"]
    )
    app.include_router(admin.router, prefix=f"{prefix}/admin", tags=["Admin"])
    app.include_router(cohorts.router, prefix=f"{prefix}/cohorts", tags=["Cohorts"])
    app.include_router(courses.router, prefix=f"{prefix}/courses", tags=["Courses"])
    app.include_router(course_admin_workspace.router, tags=["Workspace"])
    app.include_router(reviewer_workspace.router, tags=["Workspace"])
    app.include_router(shared_search.router, tags=["Workspace"])
    app.include_router(student_workspace.router, tags=["Workspace"])
    app.include_router(teacher_workspace.router, tags=["Workspace"])
    return app
