"""create glossary review assignment tables

Revision ID: 003_create_glossary_review_assignment_tables
Revises: 002_create_content_tables
Create Date: 2026-04-11 00:00:02
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "003_create_glossary_review_assignment_tables"
down_revision: Union[str, None] = "002_create_content_tables"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "glossary_scope",
        sa.Column("scope_id", sa.String(), nullable=False),
        sa.Column("scope_type", sa.String(), nullable=False),
        sa.Column("owner_ref_id", sa.String(), nullable=False),
        sa.Column("created_by", sa.String(), nullable=False),
        sa.ForeignKeyConstraint(
            ["created_by"],
            ["user_account.user_id"],
            name="fk_glossary_scope_created_by_user_account",
            ondelete="RESTRICT",
        ),
        sa.PrimaryKeyConstraint("scope_id", name="pk_glossary_scope"),
    )
    op.create_index(
        "ix_glossary_scope_owner_ref_id", "glossary_scope", ["owner_ref_id"]
    )

    op.create_table(
        "glossary_entry",
        sa.Column("glossary_entry_id", sa.String(), nullable=False),
        sa.Column("scope_id", sa.String(), nullable=False),
        sa.Column("source_term_he", sa.String(), nullable=False),
        sa.Column("normalized_term_he", sa.String(), nullable=False),
        sa.Column("target_term_ru", sa.String(), nullable=False),
        sa.Column("explanation_ru", sa.String(), nullable=True),
        sa.Column("domain_tag", sa.String(), nullable=True),
        sa.Column("status", sa.String(), nullable=False),
        sa.Column("provenance", sa.String(), nullable=True),
        sa.Column("owner_user_id", sa.String(), nullable=False),
        sa.ForeignKeyConstraint(
            ["owner_user_id"],
            ["user_account.user_id"],
            name="fk_glossary_entry_owner_user_id_user_account",
            ondelete="RESTRICT",
        ),
        sa.ForeignKeyConstraint(
            ["scope_id"],
            ["glossary_scope.scope_id"],
            name="fk_glossary_entry_scope_id_glossary_scope",
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("glossary_entry_id", name="pk_glossary_entry"),
    )
    op.create_index("ix_glossary_entry_scope_id", "glossary_entry", ["scope_id"])
    op.create_index(
        "ix_glossary_entry_normalized_term_he", "glossary_entry", ["normalized_term_he"]
    )

    op.create_table(
        "phrase_bank_entry",
        sa.Column("phrase_id", sa.String(), nullable=False),
        sa.Column("scope_id", sa.String(), nullable=False),
        sa.Column("phrase_he", sa.String(), nullable=False),
        sa.Column("phrase_ru", sa.String(), nullable=False),
        sa.Column("usage_note", sa.String(), nullable=True),
        sa.Column("pattern_tags", sa.JSON(), nullable=False),
        sa.ForeignKeyConstraint(
            ["scope_id"],
            ["glossary_scope.scope_id"],
            name="fk_phrase_bank_entry_scope_id_glossary_scope",
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("phrase_id", name="pk_phrase_bank_entry"),
    )

    op.create_table(
        "term_candidate",
        sa.Column("term_candidate_id", sa.String(), nullable=False),
        sa.Column("package_id", sa.String(), nullable=False),
        sa.Column("source_term_he", sa.String(), nullable=False),
        sa.Column("normalized_term_he", sa.String(), nullable=False),
        sa.Column("candidate_translation_ru", sa.String(), nullable=True),
        sa.Column("confidence", sa.Numeric(5, 4), nullable=True),
        sa.Column("candidate_status", sa.String(), nullable=False),
        sa.ForeignKeyConstraint(
            ["package_id"],
            ["content_package.package_id"],
            name="fk_term_candidate_package_id_content_package",
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("term_candidate_id", name="pk_term_candidate"),
    )
    op.create_index("ix_term_candidate_package_id", "term_candidate", ["package_id"])

    op.create_table(
        "exercise_set",
        sa.Column("exercise_set_id", sa.String(), nullable=False),
        sa.Column("package_id", sa.String(), nullable=False),
        sa.Column("skill_type", sa.String(), nullable=False),
        sa.Column("target_level", sa.String(), nullable=False),
        sa.Column("status", sa.String(), nullable=False),
        sa.Column("created_by", sa.String(), nullable=False),
        sa.ForeignKeyConstraint(
            ["created_by"],
            ["user_account.user_id"],
            name="fk_exercise_set_created_by_user_account",
            ondelete="RESTRICT",
        ),
        sa.ForeignKeyConstraint(
            ["package_id"],
            ["content_package.package_id"],
            name="fk_exercise_set_package_id_content_package",
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("exercise_set_id", name="pk_exercise_set"),
    )

    op.create_table(
        "exercise_item",
        sa.Column("item_id", sa.String(), nullable=False),
        sa.Column("exercise_set_id", sa.String(), nullable=False),
        sa.Column("item_order", sa.Integer(), nullable=False),
        sa.Column("item_type", sa.String(), nullable=False),
        sa.Column("prompt_payload", sa.JSON(), nullable=False),
        sa.Column("answer_schema", sa.JSON(), nullable=False),
        sa.Column("answer_key_payload", sa.JSON(), nullable=True),
        sa.Column("difficulty", sa.Numeric(4, 2), nullable=True),
        sa.Column("review_state", sa.String(), nullable=False),
        sa.ForeignKeyConstraint(
            ["exercise_set_id"],
            ["exercise_set.exercise_set_id"],
            name="fk_exercise_item_exercise_set_id_exercise_set",
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("item_id", name="pk_exercise_item"),
        sa.UniqueConstraint(
            "exercise_set_id", "item_order", name="uq_exercise_item_order"
        ),
    )

    op.create_table(
        "review_bundle",
        sa.Column("review_bundle_id", sa.String(), nullable=False),
        sa.Column("artifact_type", sa.String(), nullable=False),
        sa.Column("artifact_id", sa.String(), nullable=False),
        sa.Column("queue_type", sa.String(), nullable=False),
        sa.Column("status", sa.String(), nullable=False),
        sa.Column("severity", sa.String(), nullable=False),
        sa.Column("assigned_to", sa.String(), nullable=True),
        sa.Column("created_by", sa.String(), nullable=False),
        sa.ForeignKeyConstraint(
            ["assigned_to"],
            ["user_account.user_id"],
            name="fk_review_bundle_assigned_to_user_account",
            ondelete="SET NULL",
        ),
        sa.ForeignKeyConstraint(
            ["created_by"],
            ["user_account.user_id"],
            name="fk_review_bundle_created_by_user_account",
            ondelete="RESTRICT",
        ),
        sa.PrimaryKeyConstraint("review_bundle_id", name="pk_review_bundle"),
    )
    op.create_index(
        "ix_review_bundle_status", "review_bundle", ["queue_type", "status"]
    )

    op.create_table(
        "review_comment",
        sa.Column("review_comment_id", sa.String(), nullable=False),
        sa.Column("review_bundle_id", sa.String(), nullable=False),
        sa.Column("author_user_id", sa.String(), nullable=False),
        sa.Column("body", sa.String(), nullable=False),
        sa.ForeignKeyConstraint(
            ["author_user_id"],
            ["user_account.user_id"],
            name="fk_review_comment_author_user_id_user_account",
            ondelete="RESTRICT",
        ),
        sa.ForeignKeyConstraint(
            ["review_bundle_id"],
            ["review_bundle.review_bundle_id"],
            name="fk_review_comment_review_bundle_id_review_bundle",
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("review_comment_id", name="pk_review_comment"),
    )

    op.create_table(
        "review_decision",
        sa.Column("decision_id", sa.String(), nullable=False),
        sa.Column("review_bundle_id", sa.String(), nullable=False),
        sa.Column("reviewer_id", sa.String(), nullable=False),
        sa.Column("decision", sa.String(), nullable=False),
        sa.Column("comment", sa.String(), nullable=True),
        sa.ForeignKeyConstraint(
            ["review_bundle_id"],
            ["review_bundle.review_bundle_id"],
            name="fk_review_decision_review_bundle_id_review_bundle",
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["reviewer_id"],
            ["user_account.user_id"],
            name="fk_review_decision_reviewer_id_user_account",
            ondelete="RESTRICT",
        ),
        sa.PrimaryKeyConstraint("decision_id", name="pk_review_decision"),
    )

    op.create_table(
        "artifact_version",
        sa.Column("version_id", sa.String(), nullable=False),
        sa.Column("artifact_type", sa.String(), nullable=False),
        sa.Column("artifact_id", sa.String(), nullable=False),
        sa.Column("parent_version_id", sa.String(), nullable=True),
        sa.Column("payload_checksum", sa.String(), nullable=False),
        sa.Column("diff_summary", sa.String(), nullable=True),
        sa.Column("created_by", sa.String(), nullable=False),
        sa.ForeignKeyConstraint(
            ["created_by"],
            ["user_account.user_id"],
            name="fk_artifact_version_created_by_user_account",
            ondelete="RESTRICT",
        ),
        sa.ForeignKeyConstraint(
            ["parent_version_id"],
            ["artifact_version.version_id"],
            name="fk_artifact_version_parent_version_id_artifact_version",
            ondelete="SET NULL",
        ),
        sa.PrimaryKeyConstraint("version_id", name="pk_artifact_version"),
    )
    op.create_index(
        "ix_artifact_version_lookup",
        "artifact_version",
        ["artifact_type", "artifact_id"],
    )

    op.create_table(
        "audit_event",
        sa.Column("audit_event_id", sa.String(), nullable=False),
        sa.Column("actor_user_id", sa.String(), nullable=True),
        sa.Column("event_type", sa.String(), nullable=False),
        sa.Column("artifact_type", sa.String(), nullable=True),
        sa.Column("artifact_id", sa.String(), nullable=True),
        sa.Column("event_payload", sa.JSON(), nullable=False),
        sa.ForeignKeyConstraint(
            ["actor_user_id"],
            ["user_account.user_id"],
            name="fk_audit_event_actor_user_id_user_account",
            ondelete="SET NULL",
        ),
        sa.PrimaryKeyConstraint("audit_event_id", name="pk_audit_event"),
    )

    op.create_table(
        "assignment",
        sa.Column("assignment_id", sa.String(), nullable=False),
        sa.Column("package_id", sa.String(), nullable=False),
        sa.Column("package_version_id", sa.String(), nullable=False),
        sa.Column("cohort_id", sa.String(), nullable=False),
        sa.Column("title", sa.String(), nullable=False),
        sa.Column("due_at", sa.String(), nullable=True),
        sa.Column("visibility_mode", sa.String(), nullable=False),
        sa.Column("status", sa.String(), nullable=False),
        sa.Column("grading_mode", sa.String(), nullable=False),
        sa.Column("created_by", sa.String(), nullable=False),
        sa.ForeignKeyConstraint(
            ["cohort_id"],
            ["cohort.cohort_id"],
            name="fk_assignment_cohort_id_cohort",
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["created_by"],
            ["user_account.user_id"],
            name="fk_assignment_created_by_user_account",
            ondelete="RESTRICT",
        ),
        sa.ForeignKeyConstraint(
            ["package_id"],
            ["content_package.package_id"],
            name="fk_assignment_package_id_content_package",
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["package_version_id"],
            ["artifact_version.version_id"],
            name="fk_assignment_package_version_id_artifact_version",
            ondelete="RESTRICT",
        ),
        sa.PrimaryKeyConstraint("assignment_id", name="pk_assignment"),
    )
    op.create_index(
        "ix_assignment_cohort_status", "assignment", ["cohort_id", "status"]
    )

    op.create_table(
        "submission",
        sa.Column("submission_id", sa.String(), nullable=False),
        sa.Column("assignment_id", sa.String(), nullable=False),
        sa.Column("learner_id", sa.String(), nullable=False),
        sa.Column("submission_payload", sa.JSON(), nullable=False),
        sa.Column("submission_status", sa.String(), nullable=False),
        sa.Column("graded_score", sa.Numeric(6, 2), nullable=True),
        sa.ForeignKeyConstraint(
            ["assignment_id"],
            ["assignment.assignment_id"],
            name="fk_submission_assignment_id_assignment",
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["learner_id"],
            ["user_account.user_id"],
            name="fk_submission_learner_id_user_account",
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("submission_id", name="pk_submission"),
        sa.UniqueConstraint(
            "assignment_id", "learner_id", name="uq_submission_assignment_learner"
        ),
    )

    op.create_table(
        "learning_state",
        sa.Column("learner_id", sa.String(), nullable=False),
        sa.Column("package_id", sa.String(), nullable=False),
        sa.Column("current_text_unit_id", sa.String(), nullable=True),
        sa.Column("completion_percent", sa.Numeric(5, 2), nullable=False),
        sa.Column("weak_spots_json", sa.JSON(), nullable=False),
        sa.Column("next_recommended_action", sa.String(), nullable=True),
        sa.Column("last_seen_at", sa.String(), nullable=True),
        sa.ForeignKeyConstraint(
            ["current_text_unit_id"],
            ["text_unit.text_unit_id"],
            name="fk_learning_state_current_text_unit_id_text_unit",
            ondelete="SET NULL",
        ),
        sa.ForeignKeyConstraint(
            ["learner_id"],
            ["user_account.user_id"],
            name="fk_learning_state_learner_id_user_account",
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["package_id"],
            ["content_package.package_id"],
            name="fk_learning_state_package_id_content_package",
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("learner_id", "package_id", name="pk_learning_state"),
    )

    op.create_table(
        "learning_event",
        sa.Column("learning_event_id", sa.String(), nullable=False),
        sa.Column("learner_id", sa.String(), nullable=False),
        sa.Column("package_id", sa.String(), nullable=True),
        sa.Column("event_type", sa.String(), nullable=False),
        sa.Column("event_payload", sa.JSON(), nullable=False),
        sa.ForeignKeyConstraint(
            ["learner_id"],
            ["user_account.user_id"],
            name="fk_learning_event_learner_id_user_account",
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["package_id"],
            ["content_package.package_id"],
            name="fk_learning_event_package_id_content_package",
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("learning_event_id", name="pk_learning_event"),
    )

    op.create_table(
        "srs_card",
        sa.Column("srs_card_id", sa.String(), nullable=False),
        sa.Column("learner_id", sa.String(), nullable=False),
        sa.Column("source_ref_type", sa.String(), nullable=False),
        sa.Column("source_ref_id", sa.String(), nullable=False),
        sa.Column("review_stage", sa.Integer(), nullable=False),
        sa.Column("due_at", sa.String(), nullable=False),
        sa.Column("ease_factor", sa.Numeric(5, 2), nullable=False),
        sa.Column("lapse_count", sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(
            ["learner_id"],
            ["user_account.user_id"],
            name="fk_srs_card_learner_id_user_account",
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("srs_card_id", name="pk_srs_card"),
    )

    op.create_table(
        "search_index_job",
        sa.Column("search_index_job_id", sa.String(), nullable=False),
        sa.Column("package_id", sa.String(), nullable=False),
        sa.Column("status", sa.String(), nullable=False),
        sa.Column("details_json", sa.JSON(), nullable=False),
        sa.ForeignKeyConstraint(
            ["package_id"],
            ["content_package.package_id"],
            name="fk_search_index_job_package_id_content_package",
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("search_index_job_id", name="pk_search_index_job"),
    )

    op.create_table(
        "retrieval_trace",
        sa.Column("retrieval_trace_id", sa.String(), nullable=False),
        sa.Column("query_text", sa.String(), nullable=False),
        sa.Column("scope_json", sa.JSON(), nullable=False),
        sa.Column("result_refs_json", sa.JSON(), nullable=False),
        sa.Column("rerank_model", sa.String(), nullable=True),
        sa.Column("created_by", sa.String(), nullable=True),
        sa.ForeignKeyConstraint(
            ["created_by"],
            ["user_account.user_id"],
            name="fk_retrieval_trace_created_by_user_account",
            ondelete="SET NULL",
        ),
        sa.PrimaryKeyConstraint("retrieval_trace_id", name="pk_retrieval_trace"),
    )
    op.create_index("ix_retrieval_trace_created_by", "retrieval_trace", ["created_by"])

    op.create_table(
        "evaluation_run",
        sa.Column("evaluation_run_id", sa.String(), nullable=False),
        sa.Column("eval_suite", sa.String(), nullable=False),
        sa.Column("status", sa.String(), nullable=False),
        sa.Column("summary_json", sa.JSON(), nullable=False),
        sa.PrimaryKeyConstraint("evaluation_run_id", name="pk_evaluation_run"),
    )

    op.create_table(
        "provider_invocation_log",
        sa.Column("provider_invocation_log_id", sa.String(), nullable=False),
        sa.Column("task_type", sa.String(), nullable=False),
        sa.Column("provider_name", sa.String(), nullable=False),
        sa.Column("model_name", sa.String(), nullable=False),
        sa.Column("latency_ms", sa.Integer(), nullable=True),
        sa.Column("input_size", sa.Integer(), nullable=True),
        sa.Column("output_size", sa.Integer(), nullable=True),
        sa.Column("cost_estimate_usd", sa.Numeric(12, 6), nullable=True),
        sa.Column("success", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.PrimaryKeyConstraint(
            "provider_invocation_log_id",
            name="pk_provider_invocation_log",
        ),
    )


def downgrade() -> None:
    op.drop_table("provider_invocation_log")
    op.drop_table("evaluation_run")
    op.drop_index("ix_retrieval_trace_created_by", table_name="retrieval_trace")
    op.drop_table("retrieval_trace")
    op.drop_table("search_index_job")
    op.drop_table("srs_card")
    op.drop_table("learning_event")
    op.drop_table("learning_state")
    op.drop_table("submission")
    op.drop_index("ix_assignment_cohort_status", table_name="assignment")
    op.drop_table("assignment")
    op.drop_table("audit_event")
    op.drop_index("ix_artifact_version_lookup", table_name="artifact_version")
    op.drop_table("artifact_version")
    op.drop_table("review_decision")
    op.drop_table("review_comment")
    op.drop_index("ix_review_bundle_status", table_name="review_bundle")
    op.drop_table("review_bundle")
    op.drop_table("exercise_item")
    op.drop_table("exercise_set")
    op.drop_index("ix_term_candidate_package_id", table_name="term_candidate")
    op.drop_table("term_candidate")
    op.drop_table("phrase_bank_entry")
    op.drop_index("ix_glossary_entry_normalized_term_he", table_name="glossary_entry")
    op.drop_index("ix_glossary_entry_scope_id", table_name="glossary_entry")
    op.drop_table("glossary_entry")
    op.drop_index("ix_glossary_scope_owner_ref_id", table_name="glossary_scope")
    op.drop_table("glossary_scope")
