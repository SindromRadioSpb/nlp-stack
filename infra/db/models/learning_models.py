from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey, Numeric, PrimaryKeyConstraint, String
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.types import JSON

from infra.db.base import Base, DictMixin

if TYPE_CHECKING:
    from infra.db.models.auth_models import UserAccount
    from infra.db.models.content_models import ContentPackage, TextUnit


class LearningState(Base, DictMixin):
    __tablename__ = "learning_state"
    __table_args__ = (
        PrimaryKeyConstraint("learner_id", "package_id", name="pk_learning_state"),
    )

    learner_id: Mapped[str] = mapped_column(
        String, ForeignKey("user_account.user_id", ondelete="CASCADE"), nullable=False
    )
    package_id: Mapped[str] = mapped_column(
        String,
        ForeignKey("content_package.package_id", ondelete="CASCADE"),
        nullable=False,
    )
    current_text_unit_id: Mapped[str | None] = mapped_column(
        String, ForeignKey("text_unit.text_unit_id", ondelete="SET NULL"), nullable=True
    )
    completion_percent: Mapped[float] = mapped_column(
        Numeric(5, 2), nullable=False, default=0
    )
    weak_spots_json: Mapped[list] = mapped_column(JSON, nullable=False, default=list)
    next_recommended_action: Mapped[str | None] = mapped_column(String, nullable=True)
    last_seen_at: Mapped[str | None] = mapped_column(String, nullable=True)

    learner: Mapped["UserAccount"] = relationship(
        "UserAccount",
        back_populates="learning_states",
        cascade="save-update",
        passive_deletes=True,
        lazy="joined",
    )
    package: Mapped["ContentPackage"] = relationship(
        "ContentPackage",
        back_populates="learning_states",
        cascade="save-update",
        passive_deletes=True,
        lazy="joined",
    )
    current_text_unit: Mapped["TextUnit | None"] = relationship(
        "TextUnit",
        primaryjoin="foreign(LearningState.current_text_unit_id) == TextUnit.text_unit_id",
        back_populates="learning_state_refs",
        cascade="save-update",
        passive_deletes=True,
        lazy="joined",
    )

    def __repr__(self) -> str:
        return f"<LearningState(learner_id={self.learner_id}, package_id='{self.package_id}')>"


class LearningEvent(Base, DictMixin):
    __tablename__ = "learning_event"

    learning_event_id: Mapped[str] = mapped_column(String, primary_key=True)
    learner_id: Mapped[str] = mapped_column(
        String, ForeignKey("user_account.user_id", ondelete="CASCADE"), nullable=False
    )
    package_id: Mapped[str | None] = mapped_column(
        String,
        ForeignKey("content_package.package_id", ondelete="CASCADE"),
        nullable=True,
    )
    event_type: Mapped[str] = mapped_column(String, nullable=False)
    event_payload: Mapped[dict] = mapped_column(JSON, nullable=False, default=dict)

    learner: Mapped["UserAccount"] = relationship(
        "UserAccount",
        back_populates="learning_events",
        cascade="save-update",
        passive_deletes=True,
        lazy="joined",
    )
    package: Mapped["ContentPackage | None"] = relationship(
        "ContentPackage",
        back_populates="learning_events",
        cascade="save-update",
        passive_deletes=True,
        lazy="joined",
    )

    def __repr__(self) -> str:
        return f"<LearningEvent(learning_event_id={self.learning_event_id}, event_type='{self.event_type}')>"


class SRSCard(Base, DictMixin):
    __tablename__ = "srs_card"

    srs_card_id: Mapped[str] = mapped_column(String, primary_key=True)
    learner_id: Mapped[str] = mapped_column(
        String, ForeignKey("user_account.user_id", ondelete="CASCADE"), nullable=False
    )
    source_ref_type: Mapped[str] = mapped_column(String, nullable=False)
    source_ref_id: Mapped[str] = mapped_column(String, nullable=False)
    review_stage: Mapped[int] = mapped_column(nullable=False, default=0)
    due_at: Mapped[str] = mapped_column(String, nullable=False)
    ease_factor: Mapped[float] = mapped_column(
        Numeric(5, 2), nullable=False, default=2.50
    )
    lapse_count: Mapped[int] = mapped_column(nullable=False, default=0)

    learner: Mapped["UserAccount"] = relationship(
        "UserAccount",
        back_populates="srs_cards",
        cascade="save-update",
        passive_deletes=True,
        lazy="joined",
    )

    def __repr__(self) -> str:
        return f"<SRSCard(srs_card_id={self.srs_card_id}, source_ref_id='{self.source_ref_id}')>"
