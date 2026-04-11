from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey, Numeric, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.types import JSON

from infra.db.base import Base, DictMixin

if TYPE_CHECKING:
    from infra.db.models.auth_models import UserAccount
    from infra.db.models.content_models import ContentPackage
    from infra.db.models.course_models import Cohort
    from infra.db.models.review_models import ArtifactVersion


class Assignment(Base, DictMixin):
    __tablename__ = "assignment"

    assignment_id: Mapped[str] = mapped_column(String, primary_key=True)
    package_id: Mapped[str] = mapped_column(
        String,
        ForeignKey("content_package.package_id", ondelete="CASCADE"),
        nullable=False,
    )
    package_version_id: Mapped[str] = mapped_column(
        String,
        ForeignKey("artifact_version.version_id", ondelete="RESTRICT"),
        nullable=False,
    )
    cohort_id: Mapped[str] = mapped_column(
        String, ForeignKey("cohort.cohort_id", ondelete="CASCADE"), nullable=False
    )
    title: Mapped[str] = mapped_column(String, nullable=False)
    due_at: Mapped[str | None] = mapped_column(String, nullable=True)
    visibility_mode: Mapped[str] = mapped_column(String, nullable=False)
    status: Mapped[str] = mapped_column(String, nullable=False)
    grading_mode: Mapped[str] = mapped_column(String, nullable=False)
    created_by: Mapped[str] = mapped_column(
        String, ForeignKey("user_account.user_id", ondelete="RESTRICT"), nullable=False
    )

    package: Mapped["ContentPackage"] = relationship(
        "ContentPackage",
        back_populates="assignments",
        cascade="save-update",
        passive_deletes=True,
        lazy="select",
    )
    package_version: Mapped["ArtifactVersion"] = relationship(
        "ArtifactVersion",
        cascade="save-update",
        lazy="select",
    )
    cohort: Mapped["Cohort"] = relationship(
        "Cohort",
        back_populates="assignments",
        cascade="save-update",
        passive_deletes=True,
        lazy="select",
    )
    creator: Mapped["UserAccount"] = relationship(
        "UserAccount",
        back_populates="created_assignments",
        cascade="save-update",
        lazy="select",
    )
    submissions: Mapped[list["Submission"]] = relationship(
        "Submission",
        back_populates="assignment",
        cascade="all, delete-orphan",
        passive_deletes=True,
        lazy="select",
    )

    def __repr__(self) -> str:
        return f"<Assignment(assignment_id={self.assignment_id}, title='{self.title}')>"


class Submission(Base, DictMixin):
    __tablename__ = "submission"
    __table_args__ = (
        UniqueConstraint(
            "assignment_id", "learner_id", name="uq_submission_assignment_learner"
        ),
    )

    submission_id: Mapped[str] = mapped_column(String, primary_key=True)
    assignment_id: Mapped[str] = mapped_column(
        String,
        ForeignKey("assignment.assignment_id", ondelete="CASCADE"),
        nullable=False,
    )
    learner_id: Mapped[str] = mapped_column(
        String, ForeignKey("user_account.user_id", ondelete="CASCADE"), nullable=False
    )
    submission_payload: Mapped[dict] = mapped_column(JSON, nullable=False)
    submission_status: Mapped[str] = mapped_column(String, nullable=False)
    graded_score: Mapped[float | None] = mapped_column(Numeric(6, 2), nullable=True)

    assignment: Mapped["Assignment"] = relationship(
        "Assignment",
        back_populates="submissions",
        cascade="save-update",
        passive_deletes=True,
        lazy="select",
    )
    learner: Mapped["UserAccount"] = relationship(
        "UserAccount",
        back_populates="submissions",
        cascade="save-update",
        passive_deletes=True,
        lazy="select",
    )

    def __repr__(self) -> str:
        return f"<Submission(submission_id={self.submission_id}, assignment_id='{self.assignment_id}')>"
