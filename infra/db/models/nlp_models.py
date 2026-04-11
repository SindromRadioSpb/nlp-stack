from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey, Numeric, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.types import JSON

from infra.db.base import Base, DictMixin

if TYPE_CHECKING:
    from infra.db.models.content_models import TextUnit


class Lemma(Base, DictMixin):
    __tablename__ = "lemma"
    __table_args__ = (
        UniqueConstraint(
            "lemma_text", "root_text", "pos", name="uq_lemma_unique_shape"
        ),
    )

    lemma_id: Mapped[str] = mapped_column(String, primary_key=True)
    lemma_text: Mapped[str] = mapped_column(String, nullable=False)
    root_text: Mapped[str | None] = mapped_column(String, nullable=True)
    pos: Mapped[str | None] = mapped_column(String, nullable=True)
    default_gloss_ru: Mapped[str | None] = mapped_column(String, nullable=True)

    analyses: Mapped[list["WordFormAnalysis"]] = relationship(
        "WordFormAnalysis",
        back_populates="lemma",
        cascade="save-update",
        passive_deletes=True,
        lazy="selectin",
    )

    def __repr__(self) -> str:
        return f"<Lemma(lemma_id={self.lemma_id}, lemma_text='{self.lemma_text}')>"


class Token(Base, DictMixin):
    __tablename__ = "token"
    __table_args__ = (
        UniqueConstraint("text_unit_id", "order_index", name="uq_token_order"),
    )

    token_id: Mapped[str] = mapped_column(String, primary_key=True)
    text_unit_id: Mapped[str] = mapped_column(
        String, ForeignKey("text_unit.text_unit_id", ondelete="CASCADE"), nullable=False
    )
    order_index: Mapped[int] = mapped_column(nullable=False)
    token_text: Mapped[str] = mapped_column(String, nullable=False)
    norm_text: Mapped[str] = mapped_column(String, nullable=False)
    is_ambiguous: Mapped[bool] = mapped_column(nullable=False, default=False)

    text_unit: Mapped["TextUnit"] = relationship(
        "TextUnit",
        back_populates="tokens",
        cascade="save-update",
        passive_deletes=True,
        lazy="joined",
    )
    analyses: Mapped[list["WordFormAnalysis"]] = relationship(
        "WordFormAnalysis",
        back_populates="token",
        cascade="all, delete-orphan",
        passive_deletes=True,
        lazy="selectin",
    )
    diacritized_forms: Mapped[list["DiacritizedForm"]] = relationship(
        "DiacritizedForm",
        back_populates="token",
        cascade="all, delete-orphan",
        passive_deletes=True,
        lazy="selectin",
    )
    ambiguity_flags: Mapped[list["AmbiguityFlag"]] = relationship(
        "AmbiguityFlag",
        back_populates="token",
        cascade="all, delete-orphan",
        passive_deletes=True,
        lazy="selectin",
    )

    def __repr__(self) -> str:
        return f"<Token(token_id={self.token_id}, token_text='{self.token_text}')>"


class WordFormAnalysis(Base, DictMixin):
    __tablename__ = "word_form_analysis"

    analysis_id: Mapped[str] = mapped_column(String, primary_key=True)
    token_id: Mapped[str] = mapped_column(
        String, ForeignKey("token.token_id", ondelete="CASCADE"), nullable=False
    )
    lemma_id: Mapped[str | None] = mapped_column(
        String, ForeignKey("lemma.lemma_id", ondelete="SET NULL"), nullable=True
    )
    binyan: Mapped[str | None] = mapped_column(String, nullable=True)
    tense: Mapped[str | None] = mapped_column(String, nullable=True)
    person: Mapped[str | None] = mapped_column(String, nullable=True)
    gender: Mapped[str | None] = mapped_column(String, nullable=True)
    number_value: Mapped[str | None] = mapped_column(String, nullable=True)
    prefixes: Mapped[list] = mapped_column(JSON, nullable=False, default=list)
    suffixes: Mapped[list] = mapped_column(JSON, nullable=False, default=list)
    confidence: Mapped[float | None] = mapped_column(Numeric(5, 4), nullable=True)
    ambiguity_rank: Mapped[int] = mapped_column(nullable=False, default=1)

    token: Mapped["Token"] = relationship(
        "Token",
        back_populates="analyses",
        cascade="save-update",
        passive_deletes=True,
        lazy="joined",
    )
    lemma: Mapped["Lemma | None"] = relationship(
        "Lemma",
        back_populates="analyses",
        cascade="save-update",
        passive_deletes=True,
        lazy="joined",
    )

    def __repr__(self) -> str:
        return f"<WordFormAnalysis(analysis_id={self.analysis_id}, token_id='{self.token_id}')>"


class DiacritizedForm(Base, DictMixin):
    __tablename__ = "diacritized_form"

    diacritized_form_id: Mapped[str] = mapped_column(String, primary_key=True)
    token_id: Mapped[str] = mapped_column(
        String, ForeignKey("token.token_id", ondelete="CASCADE"), nullable=False
    )
    form_with_niqqud: Mapped[str] = mapped_column(String, nullable=False)
    stress_pattern: Mapped[str | None] = mapped_column(String, nullable=True)
    pronunciation_key: Mapped[str | None] = mapped_column(String, nullable=True)
    confidence: Mapped[float | None] = mapped_column(Numeric(5, 4), nullable=True)

    token: Mapped["Token"] = relationship(
        "Token",
        back_populates="diacritized_forms",
        cascade="save-update",
        passive_deletes=True,
        lazy="joined",
    )

    def __repr__(self) -> str:
        return f"<DiacritizedForm(diacritized_form_id={self.diacritized_form_id}, token_id='{self.token_id}')>"


class AmbiguityFlag(Base, DictMixin):
    __tablename__ = "ambiguity_flag"

    ambiguity_flag_id: Mapped[str] = mapped_column(String, primary_key=True)
    token_id: Mapped[str] = mapped_column(
        String, ForeignKey("token.token_id", ondelete="CASCADE"), nullable=False
    )
    flag_type: Mapped[str] = mapped_column(String, nullable=False)
    severity: Mapped[str] = mapped_column(String, nullable=False)
    details_json: Mapped[dict] = mapped_column(JSON, nullable=False, default=dict)

    token: Mapped["Token"] = relationship(
        "Token",
        back_populates="ambiguity_flags",
        cascade="save-update",
        passive_deletes=True,
        lazy="joined",
    )

    def __repr__(self) -> str:
        return f"<AmbiguityFlag(ambiguity_flag_id={self.ambiguity_flag_id}, flag_type='{self.flag_type}')>"
