"""add query/index tuning hotspots

Revision ID: 004_query_index_tuning_hotspots
Revises: 003_create_glossary_review_assignment_tables
Create Date: 2026-04-11 00:00:03
"""

from typing import Sequence, Union

from alembic import op


revision: str = "004_query_index_tuning_hotspots"
down_revision: Union[str, None] = "003_create_glossary_review_assignment_tables"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # inbox/list hotspots
    op.create_index(
        "ix_review_bundle_assigned_status",
        "review_bundle",
        ["assigned_to", "status", "review_bundle_id"],
    )
    op.create_index(
        "ix_assignment_cohort_status_id",
        "assignment",
        ["cohort_id", "status", "assignment_id"],
    )
    op.create_index(
        "ix_review_decision_bundle_id",
        "review_decision",
        ["review_bundle_id", "decision_id"],
    )

    # cross-entity joins and filtered list views
    op.create_index(
        "ix_content_package_source_document_id",
        "content_package",
        ["source_document_id"],
    )
    op.create_index(
        "ix_glossary_entry_scope_status",
        "glossary_entry",
        ["scope_id", "status"],
    )
    op.create_index(
        "ix_term_candidate_package_status",
        "term_candidate",
        ["package_id", "candidate_status"],
    )

    # history/event workloads
    op.create_index(
        "ix_learning_event_learner_package",
        "learning_event",
        ["learner_id", "package_id", "learning_event_id"],
    )
    op.create_index(
        "ix_learning_event_package_type",
        "learning_event",
        ["package_id", "event_type", "learning_event_id"],
    )
    op.create_index(
        "ix_audit_event_artifact_lookup",
        "audit_event",
        ["artifact_type", "artifact_id", "audit_event_id"],
    )


def downgrade() -> None:
    op.drop_index("ix_audit_event_artifact_lookup", table_name="audit_event")
    op.drop_index("ix_learning_event_package_type", table_name="learning_event")
    op.drop_index("ix_learning_event_learner_package", table_name="learning_event")
    op.drop_index("ix_term_candidate_package_status", table_name="term_candidate")
    op.drop_index("ix_glossary_entry_scope_status", table_name="glossary_entry")
    op.drop_index(
        "ix_content_package_source_document_id",
        table_name="content_package",
    )
    op.drop_index("ix_review_decision_bundle_id", table_name="review_decision")
    op.drop_index("ix_assignment_cohort_status_id", table_name="assignment")
    op.drop_index("ix_review_bundle_assigned_status", table_name="review_bundle")
