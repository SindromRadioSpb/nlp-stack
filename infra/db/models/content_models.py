from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey, Numeric, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.types import JSON

from infra.db.base import Base, DictMixin

if TYPE_CHECKING:
    from infra.db.models.assignment_models import Assignment
    from infra.db.models.auth_models import Organization, UserAccount
    from infra.db.models.course_models import Lesson
    from infra.db.models.glossary_models import TermCandidate
    from infra.db.models.learning_models import LearningEvent, LearningState
    from infra.db.models.nlp_models import Token
    from infra.db.models.review_models import ArtifactVersion, ExerciseSet


class SourceDocument(Base, DictMixin):
    __tablename__ = "source_document"

    document_id: Mapped[str] = mapped_column(String, primary_key=True)
    organization_id: Mapped[str | None] = mapped_column(
        String,
        ForeignKey("organization.organization_id", ondelete="SET NULL"),
        nullable=True,
    )
    source_type: Mapped[str] = mapped_column(String, nullable=False)
    title: Mapped[str] = mapped_column(String, nullable=False)
    language_mix: Mapped[str] = mapped_column(String, nullable=False, default="he")
    checksum_sha256: Mapped[str] = mapped_column(String, nullable=False, unique=True)
    storage_uri: Mapped[str] = mapped_column(String, nullable=False)
    ingestion_status: Mapped[str] = mapped_column(String, nullable=False)
    parse_confidence: Mapped[float | None] = mapped_column(Numeric(5, 4), nullable=True)
    created_by: Mapped[str] = mapped_column(
        String, ForeignKey("user_account.user_id", ondelete="RESTRICT"), nullable=False
    )

    organization: Mapped["Organization | None"] = relationship(
        "Organization",
        back_populates="source_documents",
        cascade="save-update",
        passive_deletes=True,
        lazy="select",
    )
    creator: Mapped["UserAccount"] = relationship(
        "UserAccount",
        back_populates="created_documents",
        cascade="save-update",
        lazy="select",
    )
    segments: Mapped[list["DocumentSegment"]] = relationship(
        "DocumentSegment",
        back_populates="document",
        cascade="all, delete-orphan",
        passive_deletes=True,
        lazy="select",
    )
    content_packages: Mapped[list["ContentPackage"]] = relationship(
        "ContentPackage",
        back_populates="source_document",
        cascade="save-update",
        passive_deletes=True,
        lazy="select",
    )

    def __repr__(self) -> str:
        return f"<SourceDocument(document_id={self.document_id}, title='{self.title}')>"


class DocumentSegment(Base, DictMixin):
    __tablename__ = "document_segment"
    __table_args__ = (
        UniqueConstraint(
            "document_id", "order_index", name="uq_document_segment_order"
        ),
    )

    segment_id: Mapped[str] = mapped_column(String, primary_key=True)
    document_id: Mapped[str] = mapped_column(
        String,
        ForeignKey("source_document.document_id", ondelete="CASCADE"),
        nullable=False,
    )
    page_no: Mapped[int | None] = mapped_column(nullable=True)
    order_index: Mapped[int] = mapped_column(nullable=False)
    segment_type: Mapped[str] = mapped_column(String, nullable=False)
    raw_text: Mapped[str | None] = mapped_column(String, nullable=True)
    normalized_text: Mapped[str | None] = mapped_column(String, nullable=True)
    layout_bbox: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    confidence: Mapped[float | None] = mapped_column(Numeric(5, 4), nullable=True)

    document: Mapped["SourceDocument"] = relationship(
        "SourceDocument",
        back_populates="segments",
        cascade="save-update",
        passive_deletes=True,
        lazy="select",
    )
    text_units: Mapped[list["TextUnit"]] = relationship(
        "TextUnit",
        back_populates="segment",
        cascade="save-update",
        passive_deletes=True,
        lazy="select",
    )

    def __repr__(self) -> str:
        return f"<DocumentSegment(segment_id={self.segment_id}, segment_type='{self.segment_type}')>"


class ContentPackage(Base, DictMixin):
    __tablename__ = "content_package"

    package_id: Mapped[str] = mapped_column(String, primary_key=True)
    lesson_id: Mapped[str | None] = mapped_column(
        String, ForeignKey("lesson.lesson_id", ondelete="SET NULL"), nullable=True
    )
    source_document_id: Mapped[str | None] = mapped_column(
        String,
        ForeignKey("source_document.document_id", ondelete="SET NULL"),
        nullable=True,
    )
    package_kind: Mapped[str] = mapped_column(String, nullable=False)
    target_level: Mapped[str] = mapped_column(String, nullable=False)
    domain_tag: Mapped[str | None] = mapped_column(String, nullable=True)
    status: Mapped[str] = mapped_column(String, nullable=False)
    review_state: Mapped[str] = mapped_column(String, nullable=False)
    current_version_id: Mapped[str | None] = mapped_column(String, nullable=True)
    created_by: Mapped[str] = mapped_column(
        String, ForeignKey("user_account.user_id", ondelete="RESTRICT"), nullable=False
    )

    lesson: Mapped["Lesson | None"] = relationship(
        "Lesson",
        back_populates="content_packages",
        cascade="save-update",
        passive_deletes=True,
        lazy="select",
    )
    source_document: Mapped["SourceDocument | None"] = relationship(
        "SourceDocument",
        back_populates="content_packages",
        cascade="save-update",
        passive_deletes=True,
        lazy="select",
    )
    creator: Mapped["UserAccount"] = relationship(
        "UserAccount",
        back_populates="created_packages",
        cascade="save-update",
        lazy="select",
    )
    current_version: Mapped["ArtifactVersion | None"] = relationship(
        "ArtifactVersion",
        primaryjoin="foreign(ContentPackage.current_version_id) == ArtifactVersion.version_id",
        back_populates="current_for_packages",
        lazy="select",
    )

    text_units: Mapped[list["TextUnit"]] = relationship(
        "TextUnit",
        back_populates="package",
        cascade="all, delete-orphan",
        passive_deletes=True,
        lazy="select",
    )
    exercise_sets: Mapped[list["ExerciseSet"]] = relationship(
        "ExerciseSet",
        back_populates="package",
        cascade="all, delete-orphan",
        passive_deletes=True,
        lazy="select",
    )
    term_candidates: Mapped[list["TermCandidate"]] = relationship(
        "TermCandidate",
        back_populates="package",
        cascade="all, delete-orphan",
        passive_deletes=True,
        lazy="select",
    )
    assignments: Mapped[list["Assignment"]] = relationship(
        "Assignment",
        back_populates="package",
        cascade="all, delete-orphan",
        passive_deletes=True,
        lazy="select",
    )
    search_jobs: Mapped[list["SearchIndexJob"]] = relationship(
        "SearchIndexJob",
        back_populates="package",
        cascade="all, delete-orphan",
        passive_deletes=True,
        lazy="select",
    )
    learning_states: Mapped[list["LearningState"]] = relationship(
        "LearningState",
        back_populates="package",
        cascade="all, delete-orphan",
        passive_deletes=True,
        lazy="select",
    )
    learning_events: Mapped[list["LearningEvent"]] = relationship(
        "LearningEvent",
        back_populates="package",
        cascade="all, delete-orphan",
        passive_deletes=True,
        lazy="select",
    )

    def __repr__(self) -> str:
        return f"<ContentPackage(package_id={self.package_id}, package_kind='{self.package_kind}')>"


class TextUnit(Base, DictMixin):
    __tablename__ = "text_unit"
    __table_args__ = (
        UniqueConstraint("package_id", "unit_order", name="uq_text_unit_order"),
    )

    text_unit_id: Mapped[str] = mapped_column(String, primary_key=True)
    package_id: Mapped[str] = mapped_column(
        String,
        ForeignKey("content_package.package_id", ondelete="CASCADE"),
        nullable=False,
    )
    segment_id: Mapped[str | None] = mapped_column(
        String,
        ForeignKey("document_segment.segment_id", ondelete="SET NULL"),
        nullable=True,
    )
    unit_order: Mapped[int] = mapped_column(nullable=False)
    source_text_he: Mapped[str] = mapped_column(String, nullable=False)
    adapted_text_he: Mapped[str | None] = mapped_column(String, nullable=True)
    aligned_text_ru: Mapped[str | None] = mapped_column(String, nullable=True)
    text_level: Mapped[str | None] = mapped_column(String, nullable=True)
    readability_score: Mapped[float | None] = mapped_column(
        Numeric(6, 3), nullable=True
    )

    package: Mapped["ContentPackage"] = relationship(
        "ContentPackage",
        back_populates="text_units",
        cascade="save-update",
        passive_deletes=True,
        lazy="select",
    )
    segment: Mapped["DocumentSegment | None"] = relationship(
        "DocumentSegment",
        back_populates="text_units",
        cascade="save-update",
        passive_deletes=True,
        lazy="select",
    )
    tokens: Mapped[list["Token"]] = relationship(
        "Token",
        back_populates="text_unit",
        cascade="all, delete-orphan",
        passive_deletes=True,
        lazy="select",
    )
    learning_state_refs: Mapped[list["LearningState"]] = relationship(
        "LearningState",
        primaryjoin="TextUnit.text_unit_id == foreign(LearningState.current_text_unit_id)",
        back_populates="current_text_unit",
        lazy="select",
    )

    def __repr__(self) -> str:
        return f"<TextUnit(text_unit_id={self.text_unit_id}, unit_order='{self.unit_order}')>"


class SearchIndexJob(Base, DictMixin):
    __tablename__ = "search_index_job"

    search_index_job_id: Mapped[str] = mapped_column(String, primary_key=True)
    package_id: Mapped[str] = mapped_column(
        String,
        ForeignKey("content_package.package_id", ondelete="CASCADE"),
        nullable=False,
    )
    status: Mapped[str] = mapped_column(String, nullable=False)
    details_json: Mapped[dict] = mapped_column(JSON, nullable=False, default=dict)

    package: Mapped["ContentPackage"] = relationship(
        "ContentPackage",
        back_populates="search_jobs",
        cascade="save-update",
        passive_deletes=True,
        lazy="select",
    )

    def __repr__(self) -> str:
        return f"<SearchIndexJob(search_index_job_id={self.search_index_job_id}, status='{self.status}')>"
