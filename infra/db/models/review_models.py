from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey, Numeric, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.types import JSON

from infra.db.base import Base, DictMixin

if TYPE_CHECKING:
    from infra.db.models.auth_models import UserAccount
    from infra.db.models.content_models import ContentPackage


class ExerciseSet(Base, DictMixin):
    __tablename__ = "exercise_set"

    exercise_set_id: Mapped[str] = mapped_column(String, primary_key=True)
    package_id: Mapped[str] = mapped_column(
        String,
        ForeignKey("content_package.package_id", ondelete="CASCADE"),
        nullable=False,
    )
    skill_type: Mapped[str] = mapped_column(String, nullable=False)
    target_level: Mapped[str] = mapped_column(String, nullable=False)
    status: Mapped[str] = mapped_column(String, nullable=False)
    created_by: Mapped[str] = mapped_column(
        String, ForeignKey("user_account.user_id", ondelete="RESTRICT"), nullable=False
    )

    package: Mapped["ContentPackage"] = relationship(
        "ContentPackage",
        back_populates="exercise_sets",
        cascade="save-update",
        passive_deletes=True,
        lazy="joined",
    )
    creator: Mapped["UserAccount"] = relationship(
        "UserAccount",
        back_populates="created_exercise_sets",
        cascade="save-update",
        lazy="joined",
    )
    items: Mapped[list["ExerciseItem"]] = relationship(
        "ExerciseItem",
        back_populates="exercise_set",
        cascade="all, delete-orphan",
        passive_deletes=True,
        lazy="selectin",
    )

    def __repr__(self) -> str:
        return f"<ExerciseSet(exercise_set_id={self.exercise_set_id}, skill_type='{self.skill_type}')>"


class ExerciseItem(Base, DictMixin):
    __tablename__ = "exercise_item"
    __table_args__ = (
        UniqueConstraint(
            "exercise_set_id", "item_order", name="uq_exercise_item_order"
        ),
    )

    item_id: Mapped[str] = mapped_column(String, primary_key=True)
    exercise_set_id: Mapped[str] = mapped_column(
        String,
        ForeignKey("exercise_set.exercise_set_id", ondelete="CASCADE"),
        nullable=False,
    )
    item_order: Mapped[int] = mapped_column(nullable=False)
    item_type: Mapped[str] = mapped_column(String, nullable=False)
    prompt_payload: Mapped[dict] = mapped_column(JSON, nullable=False)
    answer_schema: Mapped[dict] = mapped_column(JSON, nullable=False)
    answer_key_payload: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    difficulty: Mapped[float | None] = mapped_column(Numeric(4, 2), nullable=True)
    review_state: Mapped[str] = mapped_column(String, nullable=False)

    exercise_set: Mapped["ExerciseSet"] = relationship(
        "ExerciseSet",
        back_populates="items",
        cascade="save-update",
        passive_deletes=True,
        lazy="joined",
    )

    def __repr__(self) -> str:
        return f"<ExerciseItem(item_id={self.item_id}, item_type='{self.item_type}')>"


class ReviewBundle(Base, DictMixin):
    __tablename__ = "review_bundle"

    review_bundle_id: Mapped[str] = mapped_column(String, primary_key=True)
    artifact_type: Mapped[str] = mapped_column(String, nullable=False)
    artifact_id: Mapped[str] = mapped_column(String, nullable=False)
    queue_type: Mapped[str] = mapped_column(String, nullable=False)
    status: Mapped[str] = mapped_column(String, nullable=False)
    severity: Mapped[str] = mapped_column(String, nullable=False)
    assigned_to: Mapped[str | None] = mapped_column(
        String, ForeignKey("user_account.user_id", ondelete="SET NULL"), nullable=True
    )
    created_by: Mapped[str] = mapped_column(
        String, ForeignKey("user_account.user_id", ondelete="RESTRICT"), nullable=False
    )

    assignee: Mapped["UserAccount | None"] = relationship(
        "UserAccount",
        back_populates="assigned_review_bundles",
        foreign_keys=[assigned_to],
        cascade="save-update",
        passive_deletes=True,
        lazy="joined",
    )
    creator: Mapped["UserAccount"] = relationship(
        "UserAccount",
        back_populates="created_review_bundles",
        foreign_keys=[created_by],
        cascade="save-update",
        lazy="joined",
    )
    comments: Mapped[list["ReviewComment"]] = relationship(
        "ReviewComment",
        back_populates="review_bundle",
        cascade="all, delete-orphan",
        passive_deletes=True,
        lazy="selectin",
    )
    decisions: Mapped[list["ReviewDecision"]] = relationship(
        "ReviewDecision",
        back_populates="review_bundle",
        cascade="all, delete-orphan",
        passive_deletes=True,
        lazy="selectin",
    )

    def __repr__(self) -> str:
        return f"<ReviewBundle(review_bundle_id={self.review_bundle_id}, status='{self.status}')>"


class ReviewComment(Base, DictMixin):
    __tablename__ = "review_comment"

    review_comment_id: Mapped[str] = mapped_column(String, primary_key=True)
    review_bundle_id: Mapped[str] = mapped_column(
        String,
        ForeignKey("review_bundle.review_bundle_id", ondelete="CASCADE"),
        nullable=False,
    )
    author_user_id: Mapped[str] = mapped_column(
        String, ForeignKey("user_account.user_id", ondelete="RESTRICT"), nullable=False
    )
    body: Mapped[str] = mapped_column(String, nullable=False)

    review_bundle: Mapped["ReviewBundle"] = relationship(
        "ReviewBundle",
        back_populates="comments",
        cascade="save-update",
        passive_deletes=True,
        lazy="joined",
    )
    author: Mapped["UserAccount"] = relationship(
        "UserAccount",
        back_populates="review_comments",
        cascade="save-update",
        lazy="joined",
    )

    def __repr__(self) -> str:
        return f"<ReviewComment(review_comment_id={self.review_comment_id}, review_bundle_id='{self.review_bundle_id}')>"


class ReviewDecision(Base, DictMixin):
    __tablename__ = "review_decision"

    decision_id: Mapped[str] = mapped_column(String, primary_key=True)
    review_bundle_id: Mapped[str] = mapped_column(
        String,
        ForeignKey("review_bundle.review_bundle_id", ondelete="CASCADE"),
        nullable=False,
    )
    reviewer_id: Mapped[str] = mapped_column(
        String, ForeignKey("user_account.user_id", ondelete="RESTRICT"), nullable=False
    )
    decision: Mapped[str] = mapped_column(String, nullable=False)
    comment: Mapped[str | None] = mapped_column(String, nullable=True)

    review_bundle: Mapped["ReviewBundle"] = relationship(
        "ReviewBundle",
        back_populates="decisions",
        cascade="save-update",
        passive_deletes=True,
        lazy="joined",
    )
    reviewer: Mapped["UserAccount"] = relationship(
        "UserAccount",
        back_populates="review_decisions",
        cascade="save-update",
        lazy="joined",
    )

    def __repr__(self) -> str:
        return f"<ReviewDecision(decision_id={self.decision_id}, decision='{self.decision}')>"


class ArtifactVersion(Base, DictMixin):
    __tablename__ = "artifact_version"

    version_id: Mapped[str] = mapped_column(String, primary_key=True)
    artifact_type: Mapped[str] = mapped_column(String, nullable=False)
    artifact_id: Mapped[str] = mapped_column(String, nullable=False)
    parent_version_id: Mapped[str | None] = mapped_column(
        String,
        ForeignKey("artifact_version.version_id", ondelete="SET NULL"),
        nullable=True,
    )
    payload_checksum: Mapped[str] = mapped_column(String, nullable=False)
    diff_summary: Mapped[str | None] = mapped_column(String, nullable=True)
    created_by: Mapped[str] = mapped_column(
        String, ForeignKey("user_account.user_id", ondelete="RESTRICT"), nullable=False
    )

    creator: Mapped["UserAccount"] = relationship(
        "UserAccount",
        back_populates="created_artifact_versions",
        cascade="save-update",
        lazy="joined",
    )
    parent_version: Mapped["ArtifactVersion | None"] = relationship(
        "ArtifactVersion",
        remote_side=[version_id],
        back_populates="child_versions",
        cascade="save-update",
        passive_deletes=True,
        lazy="joined",
    )
    child_versions: Mapped[list["ArtifactVersion"]] = relationship(
        "ArtifactVersion",
        back_populates="parent_version",
        cascade="save-update",
        passive_deletes=True,
        lazy="selectin",
    )
    current_for_packages: Mapped[list["ContentPackage"]] = relationship(
        "ContentPackage",
        primaryjoin="ArtifactVersion.version_id == foreign(ContentPackage.current_version_id)",
        back_populates="current_version",
        cascade="save-update",
        lazy="selectin",
    )

    def __repr__(self) -> str:
        return f"<ArtifactVersion(version_id={self.version_id}, artifact_type='{self.artifact_type}')>"


class AuditEvent(Base, DictMixin):
    __tablename__ = "audit_event"

    audit_event_id: Mapped[str] = mapped_column(String, primary_key=True)
    actor_user_id: Mapped[str | None] = mapped_column(
        String, ForeignKey("user_account.user_id", ondelete="SET NULL"), nullable=True
    )
    event_type: Mapped[str] = mapped_column(String, nullable=False)
    artifact_type: Mapped[str | None] = mapped_column(String, nullable=True)
    artifact_id: Mapped[str | None] = mapped_column(String, nullable=True)
    event_payload: Mapped[dict] = mapped_column(JSON, nullable=False, default=dict)

    actor: Mapped["UserAccount | None"] = relationship(
        "UserAccount",
        back_populates="audit_events_actor",
        cascade="save-update",
        passive_deletes=True,
        lazy="joined",
    )

    def __repr__(self) -> str:
        return f"<AuditEvent(audit_event_id={self.audit_event_id}, event_type='{self.event_type}')>"
