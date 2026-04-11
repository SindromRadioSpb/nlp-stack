from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey, JSON, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from infra.db.base import Base, DictMixin

if TYPE_CHECKING:
    from infra.db.models.assignment_models import Assignment
    from infra.db.models.auth_models import Organization, UserAccount
    from infra.db.models.content_models import ContentPackage


class Course(Base, DictMixin):
    __tablename__ = "course"

    course_id: Mapped[str] = mapped_column(String, primary_key=True)
    organization_id: Mapped[str | None] = mapped_column(
        String,
        ForeignKey("organization.organization_id", ondelete="SET NULL"),
        nullable=True,
    )
    title: Mapped[str] = mapped_column(String, nullable=False)
    description: Mapped[str | None] = mapped_column(String, nullable=True)
    owner_user_id: Mapped[str | None] = mapped_column(
        String, ForeignKey("user_account.user_id", ondelete="SET NULL"), nullable=True
    )
    status: Mapped[str] = mapped_column(String, nullable=False, default="draft")

    organization: Mapped["Organization | None"] = relationship(
        "Organization",
        back_populates="courses",
        cascade="save-update",
        passive_deletes=True,
        lazy="joined",
    )
    owner: Mapped["UserAccount | None"] = relationship(
        "UserAccount",
        back_populates="owned_courses",
        cascade="save-update",
        passive_deletes=True,
        lazy="joined",
    )
    modules: Mapped[list["Module"]] = relationship(
        "Module",
        back_populates="course",
        cascade="all, delete-orphan",
        passive_deletes=True,
        lazy="selectin",
    )
    cohorts: Mapped[list["Cohort"]] = relationship(
        "Cohort",
        back_populates="course",
        cascade="all, delete-orphan",
        passive_deletes=True,
        lazy="selectin",
    )

    def __repr__(self) -> str:
        return f"<Course(course_id={self.course_id}, title='{self.title}')>"


class Module(Base, DictMixin):
    __tablename__ = "module"
    __table_args__ = (
        UniqueConstraint("course_id", "order_index", name="uq_module_course_order"),
    )

    module_id: Mapped[str] = mapped_column(String, primary_key=True)
    course_id: Mapped[str] = mapped_column(
        String, ForeignKey("course.course_id", ondelete="CASCADE"), nullable=False
    )
    title: Mapped[str] = mapped_column(String, nullable=False)
    order_index: Mapped[int] = mapped_column(nullable=False)
    target_levels: Mapped[list] = mapped_column(JSON, nullable=False, default=list)
    target_skills: Mapped[list] = mapped_column(JSON, nullable=False, default=list)
    status: Mapped[str] = mapped_column(String, nullable=False, default="draft")

    course: Mapped["Course"] = relationship(
        "Course",
        back_populates="modules",
        cascade="save-update",
        passive_deletes=True,
        lazy="joined",
    )
    lessons: Mapped[list["Lesson"]] = relationship(
        "Lesson",
        back_populates="module",
        cascade="all, delete-orphan",
        passive_deletes=True,
        lazy="selectin",
    )

    def __repr__(self) -> str:
        return f"<Module(module_id={self.module_id}, title='{self.title}')>"


class Lesson(Base, DictMixin):
    __tablename__ = "lesson"

    lesson_id: Mapped[str] = mapped_column(String, primary_key=True)
    module_id: Mapped[str] = mapped_column(
        String, ForeignKey("module.module_id", ondelete="CASCADE"), nullable=False
    )
    title: Mapped[str] = mapped_column(String, nullable=False)
    lesson_type: Mapped[str] = mapped_column(String, nullable=False)
    source_mode: Mapped[str] = mapped_column(String, nullable=False)
    publication_status: Mapped[str] = mapped_column(
        String, nullable=False, default="draft"
    )
    current_version_id: Mapped[str | None] = mapped_column(String, nullable=True)

    module: Mapped["Module"] = relationship(
        "Module",
        back_populates="lessons",
        cascade="save-update",
        passive_deletes=True,
        lazy="joined",
    )
    content_packages: Mapped[list["ContentPackage"]] = relationship(
        "ContentPackage",
        back_populates="lesson",
        cascade="save-update",
        passive_deletes=True,
        lazy="selectin",
    )

    def __repr__(self) -> str:
        return f"<Lesson(lesson_id={self.lesson_id}, title='{self.title}')>"


class Cohort(Base, DictMixin):
    __tablename__ = "cohort"

    cohort_id: Mapped[str] = mapped_column(String, primary_key=True)
    course_id: Mapped[str] = mapped_column(
        String, ForeignKey("course.course_id", ondelete="CASCADE"), nullable=False
    )
    title: Mapped[str] = mapped_column(String, nullable=False)
    status: Mapped[str] = mapped_column(String, nullable=False, default="draft")

    course: Mapped["Course"] = relationship(
        "Course",
        back_populates="cohorts",
        cascade="save-update",
        passive_deletes=True,
        lazy="joined",
    )
    members: Mapped[list["CohortMember"]] = relationship(
        "CohortMember",
        back_populates="cohort",
        cascade="all, delete-orphan",
        passive_deletes=True,
        lazy="selectin",
    )
    assignments: Mapped[list["Assignment"]] = relationship(
        "Assignment",
        back_populates="cohort",
        cascade="all, delete-orphan",
        passive_deletes=True,
        lazy="selectin",
    )

    def __repr__(self) -> str:
        return f"<Cohort(cohort_id={self.cohort_id}, title='{self.title}')>"


class CohortMember(Base, DictMixin):
    __tablename__ = "cohort_member"
    __table_args__ = (
        UniqueConstraint("cohort_id", "learner_id", name="uq_cohort_member"),
    )

    cohort_member_id: Mapped[str] = mapped_column(String, primary_key=True)
    cohort_id: Mapped[str] = mapped_column(
        String, ForeignKey("cohort.cohort_id", ondelete="CASCADE"), nullable=False
    )
    learner_id: Mapped[str] = mapped_column(
        String, ForeignKey("user_account.user_id", ondelete="CASCADE"), nullable=False
    )

    cohort: Mapped["Cohort"] = relationship(
        "Cohort",
        back_populates="members",
        cascade="save-update",
        passive_deletes=True,
        lazy="joined",
    )
    learner: Mapped["UserAccount"] = relationship(
        "UserAccount",
        back_populates="cohort_memberships",
        cascade="save-update",
        passive_deletes=True,
        lazy="joined",
    )

    def __repr__(self) -> str:
        return f"<CohortMember(cohort_member_id={self.cohort_member_id}, learner_id='{self.learner_id}')>"
