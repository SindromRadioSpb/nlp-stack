"""create content tables

Revision ID: 002_create_content_tables
Revises: 001_create_base_tables
Create Date: 2026-04-11 00:00:01
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "002_create_content_tables"
down_revision: Union[str, None] = "001_create_base_tables"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "source_document",
        sa.Column("document_id", sa.String(), nullable=False),
        sa.Column("organization_id", sa.String(), nullable=True),
        sa.Column("source_type", sa.String(), nullable=False),
        sa.Column("title", sa.String(), nullable=False),
        sa.Column("language_mix", sa.String(), nullable=False),
        sa.Column("checksum_sha256", sa.String(), nullable=False),
        sa.Column("storage_uri", sa.String(), nullable=False),
        sa.Column("ingestion_status", sa.String(), nullable=False),
        sa.Column("parse_confidence", sa.Numeric(5, 4), nullable=True),
        sa.Column("created_by", sa.String(), nullable=False),
        sa.ForeignKeyConstraint(
            ["created_by"],
            ["user_account.user_id"],
            name="fk_source_document_created_by_user_account",
            ondelete="RESTRICT",
        ),
        sa.ForeignKeyConstraint(
            ["organization_id"],
            ["organization.organization_id"],
            name="fk_source_document_organization_id_organization",
            ondelete="SET NULL",
        ),
        sa.PrimaryKeyConstraint("document_id", name="pk_source_document"),
        sa.UniqueConstraint(
            "checksum_sha256", name="uq_source_document_checksum_sha256"
        ),
    )
    op.create_index(
        "ix_source_document_organization_id", "source_document", ["organization_id"]
    )

    op.create_table(
        "document_segment",
        sa.Column("segment_id", sa.String(), nullable=False),
        sa.Column("document_id", sa.String(), nullable=False),
        sa.Column("page_no", sa.Integer(), nullable=True),
        sa.Column("order_index", sa.Integer(), nullable=False),
        sa.Column("segment_type", sa.String(), nullable=False),
        sa.Column("raw_text", sa.String(), nullable=True),
        sa.Column("normalized_text", sa.String(), nullable=True),
        sa.Column("layout_bbox", sa.JSON(), nullable=True),
        sa.Column("confidence", sa.Numeric(5, 4), nullable=True),
        sa.ForeignKeyConstraint(
            ["document_id"],
            ["source_document.document_id"],
            name="fk_document_segment_document_id_source_document",
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("segment_id", name="pk_document_segment"),
        sa.UniqueConstraint(
            "document_id", "order_index", name="uq_document_segment_order"
        ),
    )
    op.create_index(
        "idx_document_segment_document_order",
        "document_segment",
        ["document_id", "order_index"],
    )

    op.create_table(
        "content_package",
        sa.Column("package_id", sa.String(), nullable=False),
        sa.Column("lesson_id", sa.String(), nullable=True),
        sa.Column("source_document_id", sa.String(), nullable=True),
        sa.Column("package_kind", sa.String(), nullable=False),
        sa.Column("target_level", sa.String(), nullable=False),
        sa.Column("domain_tag", sa.String(), nullable=True),
        sa.Column("status", sa.String(), nullable=False),
        sa.Column("review_state", sa.String(), nullable=False),
        sa.Column("current_version_id", sa.String(), nullable=True),
        sa.Column("created_by", sa.String(), nullable=False),
        sa.ForeignKeyConstraint(
            ["created_by"],
            ["user_account.user_id"],
            name="fk_content_package_created_by_user_account",
            ondelete="RESTRICT",
        ),
        sa.ForeignKeyConstraint(
            ["lesson_id"],
            ["lesson.lesson_id"],
            name="fk_content_package_lesson_id_lesson",
            ondelete="SET NULL",
        ),
        sa.ForeignKeyConstraint(
            ["source_document_id"],
            ["source_document.document_id"],
            name="fk_content_package_source_document_id_source_document",
            ondelete="SET NULL",
        ),
        sa.PrimaryKeyConstraint("package_id", name="pk_content_package"),
    )
    op.create_index(
        "idx_content_package_status", "content_package", ["status", "review_state"]
    )

    op.create_table(
        "text_unit",
        sa.Column("text_unit_id", sa.String(), nullable=False),
        sa.Column("package_id", sa.String(), nullable=False),
        sa.Column("segment_id", sa.String(), nullable=True),
        sa.Column("unit_order", sa.Integer(), nullable=False),
        sa.Column("source_text_he", sa.String(), nullable=False),
        sa.Column("adapted_text_he", sa.String(), nullable=True),
        sa.Column("aligned_text_ru", sa.String(), nullable=True),
        sa.Column("text_level", sa.String(), nullable=True),
        sa.Column("readability_score", sa.Numeric(6, 3), nullable=True),
        sa.ForeignKeyConstraint(
            ["package_id"],
            ["content_package.package_id"],
            name="fk_text_unit_package_id_content_package",
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["segment_id"],
            ["document_segment.segment_id"],
            name="fk_text_unit_segment_id_document_segment",
            ondelete="SET NULL",
        ),
        sa.PrimaryKeyConstraint("text_unit_id", name="pk_text_unit"),
        sa.UniqueConstraint("package_id", "unit_order", name="uq_text_unit_order"),
    )
    op.create_index(
        "idx_text_unit_package_order", "text_unit", ["package_id", "unit_order"]
    )

    op.create_table(
        "lemma",
        sa.Column("lemma_id", sa.String(), nullable=False),
        sa.Column("lemma_text", sa.String(), nullable=False),
        sa.Column("root_text", sa.String(), nullable=True),
        sa.Column("pos", sa.String(), nullable=True),
        sa.Column("default_gloss_ru", sa.String(), nullable=True),
        sa.PrimaryKeyConstraint("lemma_id", name="pk_lemma"),
        sa.UniqueConstraint(
            "lemma_text", "root_text", "pos", name="uq_lemma_unique_shape"
        ),
    )
    op.create_index("idx_lemma_text", "lemma", ["lemma_text"])

    op.create_table(
        "token",
        sa.Column("token_id", sa.String(), nullable=False),
        sa.Column("text_unit_id", sa.String(), nullable=False),
        sa.Column("order_index", sa.Integer(), nullable=False),
        sa.Column("token_text", sa.String(), nullable=False),
        sa.Column("norm_text", sa.String(), nullable=False),
        sa.Column(
            "is_ambiguous", sa.Boolean(), nullable=False, server_default=sa.false()
        ),
        sa.ForeignKeyConstraint(
            ["text_unit_id"],
            ["text_unit.text_unit_id"],
            name="fk_token_text_unit_id_text_unit",
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("token_id", name="pk_token"),
        sa.UniqueConstraint("text_unit_id", "order_index", name="uq_token_order"),
    )
    op.create_index(
        "idx_token_text_unit_order", "token", ["text_unit_id", "order_index"]
    )

    op.create_table(
        "word_form_analysis",
        sa.Column("analysis_id", sa.String(), nullable=False),
        sa.Column("token_id", sa.String(), nullable=False),
        sa.Column("lemma_id", sa.String(), nullable=True),
        sa.Column("binyan", sa.String(), nullable=True),
        sa.Column("tense", sa.String(), nullable=True),
        sa.Column("person", sa.String(), nullable=True),
        sa.Column("gender", sa.String(), nullable=True),
        sa.Column("number_value", sa.String(), nullable=True),
        sa.Column("prefixes", sa.JSON(), nullable=False),
        sa.Column("suffixes", sa.JSON(), nullable=False),
        sa.Column("confidence", sa.Numeric(5, 4), nullable=True),
        sa.Column("ambiguity_rank", sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(
            ["lemma_id"],
            ["lemma.lemma_id"],
            name="fk_word_form_analysis_lemma_id_lemma",
            ondelete="SET NULL",
        ),
        sa.ForeignKeyConstraint(
            ["token_id"],
            ["token.token_id"],
            name="fk_word_form_analysis_token_id_token",
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("analysis_id", name="pk_word_form_analysis"),
    )
    op.create_index(
        "idx_analysis_token", "word_form_analysis", ["token_id", "ambiguity_rank"]
    )

    op.create_table(
        "diacritized_form",
        sa.Column("diacritized_form_id", sa.String(), nullable=False),
        sa.Column("token_id", sa.String(), nullable=False),
        sa.Column("form_with_niqqud", sa.String(), nullable=False),
        sa.Column("stress_pattern", sa.String(), nullable=True),
        sa.Column("pronunciation_key", sa.String(), nullable=True),
        sa.Column("confidence", sa.Numeric(5, 4), nullable=True),
        sa.ForeignKeyConstraint(
            ["token_id"],
            ["token.token_id"],
            name="fk_diacritized_form_token_id_token",
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("diacritized_form_id", name="pk_diacritized_form"),
    )

    op.create_table(
        "ambiguity_flag",
        sa.Column("ambiguity_flag_id", sa.String(), nullable=False),
        sa.Column("token_id", sa.String(), nullable=False),
        sa.Column("flag_type", sa.String(), nullable=False),
        sa.Column("severity", sa.String(), nullable=False),
        sa.Column("details_json", sa.JSON(), nullable=False),
        sa.ForeignKeyConstraint(
            ["token_id"],
            ["token.token_id"],
            name="fk_ambiguity_flag_token_id_token",
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("ambiguity_flag_id", name="pk_ambiguity_flag"),
    )


def downgrade() -> None:
    op.drop_table("ambiguity_flag")
    op.drop_table("diacritized_form")
    op.drop_index("idx_analysis_token", table_name="word_form_analysis")
    op.drop_table("word_form_analysis")
    op.drop_index("idx_token_text_unit_order", table_name="token")
    op.drop_table("token")
    op.drop_index("idx_lemma_text", table_name="lemma")
    op.drop_table("lemma")
    op.drop_index("idx_text_unit_package_order", table_name="text_unit")
    op.drop_table("text_unit")
    op.drop_index("idx_content_package_status", table_name="content_package")
    op.drop_table("content_package")
    op.drop_index("idx_document_segment_document_order", table_name="document_segment")
    op.drop_table("document_segment")
    op.drop_index("ix_source_document_organization_id", table_name="source_document")
    op.drop_table("source_document")
