from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import Boolean, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from infra.db.base import Base, DictMixin

if TYPE_CHECKING:
    from infra.db.models.assignment_models import Assignment, Submission
    from infra.db.models.content_models import ContentPackage, SourceDocument
    from infra.db.models.course_models import CohortMember, Course
    from infra.db.models.glossary_models import GlossaryEntry, GlossaryScope
    from infra.db.models.learning_models import LearningEvent, LearningState, SRSCard
    from infra.db.models.review_models import (
        ArtifactVersion,
        AuditEvent,
        ExerciseSet,
        ReviewBundle,
        ReviewComment,
        ReviewDecision,
    )
    from infra.db.models.telemetry_models import RetrievalTrace


class Organization(Base, DictMixin):
    __tablename__ = "organization"

    organization_id: Mapped[str] = mapped_column(String, primary_key=True)
    name: Mapped[str] = mapped_column(String, nullable=False)
    slug: Mapped[str] = mapped_column(String, nullable=False, unique=True)

    user_accounts: Mapped[list["UserAccount"]] = relationship(
        "UserAccount",
        back_populates="organization",
        cascade="save-update",
        passive_deletes=True,
        lazy="select",
    )
    courses: Mapped[list["Course"]] = relationship(
        "Course",
        back_populates="organization",
        cascade="save-update",
        passive_deletes=True,
        lazy="select",
    )
    source_documents: Mapped[list["SourceDocument"]] = relationship(
        "SourceDocument",
        back_populates="organization",
        cascade="save-update",
        passive_deletes=True,
        lazy="select",
    )

    def __repr__(self) -> str:
        return f"<Organization(organization_id={self.organization_id}, slug='{self.slug}')>"


class UserAccount(Base, DictMixin):
    __tablename__ = "user_account"

    user_id: Mapped[str] = mapped_column(String, primary_key=True)
    organization_id: Mapped[str | None] = mapped_column(
        String,
        ForeignKey("organization.organization_id", ondelete="SET NULL"),
        nullable=True,
    )
    email: Mapped[str] = mapped_column(String, nullable=False, unique=True)
    display_name: Mapped[str] = mapped_column(String, nullable=False)
    locale: Mapped[str] = mapped_column(String, nullable=False, default="ru")
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)

    organization: Mapped["Organization | None"] = relationship(
        "Organization",
        back_populates="user_accounts",
        cascade="save-update",
        passive_deletes=True,
        lazy="select",
    )
    user_roles: Mapped[list["UserRole"]] = relationship(
        "UserRole",
        back_populates="user",
        cascade="all, delete-orphan",
        passive_deletes=True,
        lazy="select",
    )
    roles: Mapped[list["Role"]] = relationship(
        "Role",
        secondary="user_role",
        back_populates="users",
        overlaps="user_roles,user,role",
        lazy="select",
    )

    owned_courses: Mapped[list["Course"]] = relationship(
        "Course",
        back_populates="owner",
        cascade="save-update",
        passive_deletes=True,
        lazy="select",
    )
    cohort_memberships: Mapped[list["CohortMember"]] = relationship(
        "CohortMember",
        back_populates="learner",
        cascade="all, delete-orphan",
        passive_deletes=True,
        lazy="select",
    )
    created_documents: Mapped[list["SourceDocument"]] = relationship(
        "SourceDocument",
        back_populates="creator",
        cascade="save-update",
        lazy="select",
    )
    created_packages: Mapped[list["ContentPackage"]] = relationship(
        "ContentPackage",
        back_populates="creator",
        cascade="save-update",
        lazy="select",
    )

    created_glossary_scopes: Mapped[list["GlossaryScope"]] = relationship(
        "GlossaryScope",
        back_populates="creator",
        cascade="save-update",
        lazy="select",
    )
    owned_glossary_entries: Mapped[list["GlossaryEntry"]] = relationship(
        "GlossaryEntry",
        back_populates="owner",
        cascade="save-update",
        lazy="select",
    )

    created_exercise_sets: Mapped[list["ExerciseSet"]] = relationship(
        "ExerciseSet",
        back_populates="creator",
        cascade="save-update",
        lazy="select",
    )
    assigned_review_bundles: Mapped[list["ReviewBundle"]] = relationship(
        "ReviewBundle",
        back_populates="assignee",
        foreign_keys="ReviewBundle.assigned_to",
        cascade="save-update",
        passive_deletes=True,
        lazy="select",
    )
    created_review_bundles: Mapped[list["ReviewBundle"]] = relationship(
        "ReviewBundle",
        back_populates="creator",
        foreign_keys="ReviewBundle.created_by",
        cascade="save-update",
        lazy="select",
    )
    review_comments: Mapped[list["ReviewComment"]] = relationship(
        "ReviewComment",
        back_populates="author",
        cascade="save-update",
        lazy="select",
    )
    review_decisions: Mapped[list["ReviewDecision"]] = relationship(
        "ReviewDecision",
        back_populates="reviewer",
        cascade="save-update",
        lazy="select",
    )
    created_artifact_versions: Mapped[list["ArtifactVersion"]] = relationship(
        "ArtifactVersion",
        back_populates="creator",
        cascade="save-update",
        lazy="select",
    )
    audit_events_actor: Mapped[list["AuditEvent"]] = relationship(
        "AuditEvent",
        back_populates="actor",
        cascade="save-update",
        passive_deletes=True,
        lazy="select",
    )

    created_assignments: Mapped[list["Assignment"]] = relationship(
        "Assignment",
        back_populates="creator",
        cascade="save-update",
        lazy="select",
    )
    submissions: Mapped[list["Submission"]] = relationship(
        "Submission",
        back_populates="learner",
        cascade="all, delete-orphan",
        passive_deletes=True,
        lazy="select",
    )

    learning_states: Mapped[list["LearningState"]] = relationship(
        "LearningState",
        back_populates="learner",
        cascade="all, delete-orphan",
        passive_deletes=True,
        lazy="select",
    )
    learning_events: Mapped[list["LearningEvent"]] = relationship(
        "LearningEvent",
        back_populates="learner",
        cascade="all, delete-orphan",
        passive_deletes=True,
        lazy="select",
    )
    srs_cards: Mapped[list["SRSCard"]] = relationship(
        "SRSCard",
        back_populates="learner",
        cascade="all, delete-orphan",
        passive_deletes=True,
        lazy="select",
    )

    retrieval_traces: Mapped[list["RetrievalTrace"]] = relationship(
        "RetrievalTrace",
        back_populates="creator",
        cascade="save-update",
        passive_deletes=True,
        lazy="select",
    )

    def __repr__(self) -> str:
        return f"<UserAccount(user_id={self.user_id}, email='{self.email}')>"


class Role(Base, DictMixin):
    __tablename__ = "role"

    role_id: Mapped[str] = mapped_column(String, primary_key=True)
    code: Mapped[str] = mapped_column(String, nullable=False, unique=True)
    title: Mapped[str] = mapped_column(String, nullable=False)

    user_roles: Mapped[list["UserRole"]] = relationship(
        "UserRole",
        back_populates="role",
        cascade="all, delete-orphan",
        passive_deletes=True,
        overlaps="users,roles",
        lazy="select",
    )
    users: Mapped[list["UserAccount"]] = relationship(
        "UserAccount",
        secondary="user_role",
        back_populates="roles",
        overlaps="user_roles,user,role",
        lazy="select",
    )

    def __repr__(self) -> str:
        return f"<Role(role_id={self.role_id}, code='{self.code}')>"


class UserRole(Base, DictMixin):
    __tablename__ = "user_role"

    user_role_id: Mapped[str] = mapped_column(String, primary_key=True)
    user_id: Mapped[str] = mapped_column(
        String, ForeignKey("user_account.user_id", ondelete="CASCADE"), nullable=False
    )
    role_id: Mapped[str] = mapped_column(
        String, ForeignKey("role.role_id", ondelete="CASCADE"), nullable=False
    )

    user: Mapped["UserAccount"] = relationship(
        "UserAccount",
        back_populates="user_roles",
        cascade="save-update",
        passive_deletes=True,
        overlaps="roles,users",
        lazy="select",
    )
    role: Mapped["Role"] = relationship(
        "Role",
        back_populates="user_roles",
        cascade="save-update",
        passive_deletes=True,
        overlaps="roles,users",
        lazy="select",
    )

    def __repr__(self) -> str:
        return f"<UserRole(user_role_id={self.user_role_id}, user_id='{self.user_id}')>"
