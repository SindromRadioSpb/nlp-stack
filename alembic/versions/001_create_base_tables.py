"""create base tables

Revision ID: 001_create_base_tables
Revises:
Create Date: 2026-04-11 00:00:00
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "001_create_base_tables"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "organization",
        sa.Column("organization_id", sa.String(), nullable=False),
        sa.Column("name", sa.String(), nullable=False),
        sa.Column("slug", sa.String(), nullable=False),
        sa.PrimaryKeyConstraint("organization_id", name="pk_organization"),
        sa.UniqueConstraint("slug", name="uq_organization_slug"),
    )

    op.create_table(
        "user_account",
        sa.Column("user_id", sa.String(), nullable=False),
        sa.Column("organization_id", sa.String(), nullable=True),
        sa.Column("email", sa.String(), nullable=False),
        sa.Column("display_name", sa.String(), nullable=False),
        sa.Column("locale", sa.String(), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.ForeignKeyConstraint(
            ["organization_id"],
            ["organization.organization_id"],
            name="fk_user_account_organization_id_organization",
            ondelete="SET NULL",
        ),
        sa.PrimaryKeyConstraint("user_id", name="pk_user_account"),
        sa.UniqueConstraint("email", name="uq_user_account_email"),
    )

    op.create_table(
        "role",
        sa.Column("role_id", sa.String(), nullable=False),
        sa.Column("code", sa.String(), nullable=False),
        sa.Column("title", sa.String(), nullable=False),
        sa.PrimaryKeyConstraint("role_id", name="pk_role"),
        sa.UniqueConstraint("code", name="uq_role_code"),
    )

    op.create_table(
        "user_role",
        sa.Column("user_role_id", sa.String(), nullable=False),
        sa.Column("user_id", sa.String(), nullable=False),
        sa.Column("role_id", sa.String(), nullable=False),
        sa.ForeignKeyConstraint(
            ["role_id"],
            ["role.role_id"],
            name="fk_user_role_role_id_role",
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["user_id"],
            ["user_account.user_id"],
            name="fk_user_role_user_id_user_account",
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("user_role_id", name="pk_user_role"),
    )
    op.create_index("ix_user_role_user_id", "user_role", ["user_id"])
    op.create_index("ix_user_role_role_id", "user_role", ["role_id"])

    op.create_table(
        "course",
        sa.Column("course_id", sa.String(), nullable=False),
        sa.Column("organization_id", sa.String(), nullable=True),
        sa.Column("title", sa.String(), nullable=False),
        sa.Column("description", sa.String(), nullable=True),
        sa.Column("owner_user_id", sa.String(), nullable=True),
        sa.Column("status", sa.String(), nullable=False),
        sa.ForeignKeyConstraint(
            ["organization_id"],
            ["organization.organization_id"],
            name="fk_course_organization_id_organization",
            ondelete="SET NULL",
        ),
        sa.ForeignKeyConstraint(
            ["owner_user_id"],
            ["user_account.user_id"],
            name="fk_course_owner_user_id_user_account",
            ondelete="SET NULL",
        ),
        sa.PrimaryKeyConstraint("course_id", name="pk_course"),
    )
    op.create_index("ix_course_organization_id", "course", ["organization_id"])
    op.create_index("ix_course_owner_user_id", "course", ["owner_user_id"])

    op.create_table(
        "module",
        sa.Column("module_id", sa.String(), nullable=False),
        sa.Column("course_id", sa.String(), nullable=False),
        sa.Column("title", sa.String(), nullable=False),
        sa.Column("order_index", sa.Integer(), nullable=False),
        sa.Column("target_levels", sa.JSON(), nullable=False),
        sa.Column("target_skills", sa.JSON(), nullable=False),
        sa.Column("status", sa.String(), nullable=False),
        sa.ForeignKeyConstraint(
            ["course_id"],
            ["course.course_id"],
            name="fk_module_course_id_course",
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("module_id", name="pk_module"),
        sa.UniqueConstraint("course_id", "order_index", name="uq_module_course_order"),
    )
    op.create_index("ix_module_course_id", "module", ["course_id"])

    op.create_table(
        "lesson",
        sa.Column("lesson_id", sa.String(), nullable=False),
        sa.Column("module_id", sa.String(), nullable=False),
        sa.Column("title", sa.String(), nullable=False),
        sa.Column("lesson_type", sa.String(), nullable=False),
        sa.Column("source_mode", sa.String(), nullable=False),
        sa.Column("publication_status", sa.String(), nullable=False),
        sa.Column("current_version_id", sa.String(), nullable=True),
        sa.ForeignKeyConstraint(
            ["module_id"],
            ["module.module_id"],
            name="fk_lesson_module_id_module",
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("lesson_id", name="pk_lesson"),
    )
    op.create_index("ix_lesson_module_id", "lesson", ["module_id"])

    op.create_table(
        "cohort",
        sa.Column("cohort_id", sa.String(), nullable=False),
        sa.Column("course_id", sa.String(), nullable=False),
        sa.Column("title", sa.String(), nullable=False),
        sa.Column("status", sa.String(), nullable=False),
        sa.ForeignKeyConstraint(
            ["course_id"],
            ["course.course_id"],
            name="fk_cohort_course_id_course",
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("cohort_id", name="pk_cohort"),
    )
    op.create_index("ix_cohort_course_id", "cohort", ["course_id"])

    op.create_table(
        "cohort_member",
        sa.Column("cohort_member_id", sa.String(), nullable=False),
        sa.Column("cohort_id", sa.String(), nullable=False),
        sa.Column("learner_id", sa.String(), nullable=False),
        sa.ForeignKeyConstraint(
            ["cohort_id"],
            ["cohort.cohort_id"],
            name="fk_cohort_member_cohort_id_cohort",
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["learner_id"],
            ["user_account.user_id"],
            name="fk_cohort_member_learner_id_user_account",
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("cohort_member_id", name="pk_cohort_member"),
        sa.UniqueConstraint("cohort_id", "learner_id", name="uq_cohort_member"),
    )
    op.create_index("ix_cohort_member_cohort_id", "cohort_member", ["cohort_id"])
    op.create_index("ix_cohort_member_learner_id", "cohort_member", ["learner_id"])


def downgrade() -> None:
    op.drop_index("ix_cohort_member_learner_id", table_name="cohort_member")
    op.drop_index("ix_cohort_member_cohort_id", table_name="cohort_member")
    op.drop_table("cohort_member")
    op.drop_index("ix_cohort_course_id", table_name="cohort")
    op.drop_table("cohort")
    op.drop_index("ix_lesson_module_id", table_name="lesson")
    op.drop_table("lesson")
    op.drop_index("ix_module_course_id", table_name="module")
    op.drop_table("module")
    op.drop_index("ix_course_owner_user_id", table_name="course")
    op.drop_index("ix_course_organization_id", table_name="course")
    op.drop_table("course")
    op.drop_index("ix_user_role_role_id", table_name="user_role")
    op.drop_index("ix_user_role_user_id", table_name="user_role")
    op.drop_table("user_role")
    op.drop_table("role")
    op.drop_table("user_account")
    op.drop_table("organization")
