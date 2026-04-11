from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey, Integer, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.types import JSON

from infra.db.base import Base, DictMixin

if TYPE_CHECKING:
    from infra.db.models.auth_models import UserAccount


class RetrievalTrace(Base, DictMixin):
    __tablename__ = "retrieval_trace"

    retrieval_trace_id: Mapped[str] = mapped_column(String, primary_key=True)
    query_text: Mapped[str] = mapped_column(String, nullable=False)
    scope_json: Mapped[dict] = mapped_column(JSON, nullable=False, default=dict)
    result_refs_json: Mapped[list] = mapped_column(JSON, nullable=False, default=list)
    rerank_model: Mapped[str | None] = mapped_column(String, nullable=True)
    created_by: Mapped[str | None] = mapped_column(
        String, ForeignKey("user_account.user_id", ondelete="SET NULL"), nullable=True
    )

    creator: Mapped["UserAccount | None"] = relationship(
        "UserAccount",
        back_populates="retrieval_traces",
        cascade="save-update",
        passive_deletes=True,
        lazy="joined",
    )

    def __repr__(self) -> str:
        return f"<RetrievalTrace(retrieval_trace_id={self.retrieval_trace_id}, query_text='{self.query_text}')>"


class EvaluationRun(Base, DictMixin):
    __tablename__ = "evaluation_run"

    evaluation_run_id: Mapped[str] = mapped_column(String, primary_key=True)
    eval_suite: Mapped[str] = mapped_column(String, nullable=False)
    status: Mapped[str] = mapped_column(String, nullable=False)
    summary_json: Mapped[dict] = mapped_column(JSON, nullable=False, default=dict)

    def __repr__(self) -> str:
        return f"<EvaluationRun(evaluation_run_id={self.evaluation_run_id}, status='{self.status}')>"


class ProviderInvocationLog(Base, DictMixin):
    __tablename__ = "provider_invocation_log"

    provider_invocation_log_id: Mapped[str] = mapped_column(String, primary_key=True)
    task_type: Mapped[str] = mapped_column(String, nullable=False)
    provider_name: Mapped[str] = mapped_column(String, nullable=False)
    model_name: Mapped[str] = mapped_column(String, nullable=False)
    latency_ms: Mapped[int | None] = mapped_column(Integer, nullable=True)
    input_size: Mapped[int | None] = mapped_column(Integer, nullable=True)
    output_size: Mapped[int | None] = mapped_column(Integer, nullable=True)
    cost_estimate_usd: Mapped[float | None] = mapped_column(
        Numeric(12, 6), nullable=True
    )
    success: Mapped[bool] = mapped_column(nullable=False, default=True)

    def __repr__(self) -> str:
        return f"<ProviderInvocationLog(provider_invocation_log_id={self.provider_invocation_log_id}, provider_name='{self.provider_name}')>"
