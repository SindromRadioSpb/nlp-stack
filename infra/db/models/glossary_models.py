from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.types import JSON

from infra.db.base import Base, DictMixin

if TYPE_CHECKING:
    from infra.db.models.auth_models import UserAccount
    from infra.db.models.content_models import ContentPackage


class GlossaryScope(Base, DictMixin):
    __tablename__ = "glossary_scope"

    scope_id: Mapped[str] = mapped_column(String, primary_key=True)
    scope_type: Mapped[str] = mapped_column(String, nullable=False)
    owner_ref_id: Mapped[str] = mapped_column(String, nullable=False)
    created_by: Mapped[str] = mapped_column(
        String, ForeignKey("user_account.user_id", ondelete="RESTRICT"), nullable=False
    )

    creator: Mapped["UserAccount"] = relationship(
        "UserAccount",
        back_populates="created_glossary_scopes",
        cascade="save-update",
        lazy="joined",
    )
    entries: Mapped[list["GlossaryEntry"]] = relationship(
        "GlossaryEntry",
        back_populates="scope",
        cascade="all, delete-orphan",
        passive_deletes=True,
        lazy="selectin",
    )
    phrase_entries: Mapped[list["PhraseBankEntry"]] = relationship(
        "PhraseBankEntry",
        back_populates="scope",
        cascade="all, delete-orphan",
        passive_deletes=True,
        lazy="selectin",
    )

    def __repr__(self) -> str:
        return (
            f"<GlossaryScope(scope_id={self.scope_id}, scope_type='{self.scope_type}')>"
        )


class GlossaryEntry(Base, DictMixin):
    __tablename__ = "glossary_entry"

    glossary_entry_id: Mapped[str] = mapped_column(String, primary_key=True)
    scope_id: Mapped[str] = mapped_column(
        String,
        ForeignKey("glossary_scope.scope_id", ondelete="CASCADE"),
        nullable=False,
    )
    source_term_he: Mapped[str] = mapped_column(String, nullable=False)
    normalized_term_he: Mapped[str] = mapped_column(String, nullable=False)
    target_term_ru: Mapped[str] = mapped_column(String, nullable=False)
    explanation_ru: Mapped[str | None] = mapped_column(String, nullable=True)
    domain_tag: Mapped[str | None] = mapped_column(String, nullable=True)
    status: Mapped[str] = mapped_column(String, nullable=False)
    provenance: Mapped[str | None] = mapped_column(String, nullable=True)
    owner_user_id: Mapped[str] = mapped_column(
        String, ForeignKey("user_account.user_id", ondelete="RESTRICT"), nullable=False
    )

    scope: Mapped["GlossaryScope"] = relationship(
        "GlossaryScope",
        back_populates="entries",
        cascade="save-update",
        passive_deletes=True,
        lazy="joined",
    )
    owner: Mapped["UserAccount"] = relationship(
        "UserAccount",
        back_populates="owned_glossary_entries",
        cascade="save-update",
        lazy="joined",
    )

    def __repr__(self) -> str:
        return f"<GlossaryEntry(glossary_entry_id={self.glossary_entry_id}, source_term_he='{self.source_term_he}')>"


class PhraseBankEntry(Base, DictMixin):
    __tablename__ = "phrase_bank_entry"

    phrase_id: Mapped[str] = mapped_column(String, primary_key=True)
    scope_id: Mapped[str] = mapped_column(
        String,
        ForeignKey("glossary_scope.scope_id", ondelete="CASCADE"),
        nullable=False,
    )
    phrase_he: Mapped[str] = mapped_column(String, nullable=False)
    phrase_ru: Mapped[str] = mapped_column(String, nullable=False)
    usage_note: Mapped[str | None] = mapped_column(String, nullable=True)
    pattern_tags: Mapped[list] = mapped_column(JSON, nullable=False, default=list)

    scope: Mapped["GlossaryScope"] = relationship(
        "GlossaryScope",
        back_populates="phrase_entries",
        cascade="save-update",
        passive_deletes=True,
        lazy="joined",
    )

    def __repr__(self) -> str:
        return f"<PhraseBankEntry(phrase_id={self.phrase_id}, phrase_he='{self.phrase_he}')>"


class TermCandidate(Base, DictMixin):
    __tablename__ = "term_candidate"

    term_candidate_id: Mapped[str] = mapped_column(String, primary_key=True)
    package_id: Mapped[str] = mapped_column(
        String,
        ForeignKey("content_package.package_id", ondelete="CASCADE"),
        nullable=False,
    )
    source_term_he: Mapped[str] = mapped_column(String, nullable=False)
    normalized_term_he: Mapped[str] = mapped_column(String, nullable=False)
    candidate_translation_ru: Mapped[str | None] = mapped_column(String, nullable=True)
    confidence: Mapped[float | None] = mapped_column(Numeric(5, 4), nullable=True)
    candidate_status: Mapped[str] = mapped_column(String, nullable=False)

    package: Mapped["ContentPackage"] = relationship(
        "ContentPackage",
        back_populates="term_candidates",
        cascade="save-update",
        passive_deletes=True,
        lazy="joined",
    )

    def __repr__(self) -> str:
        return f"<TermCandidate(term_candidate_id={self.term_candidate_id}, source_term_he='{self.source_term_he}')>"
