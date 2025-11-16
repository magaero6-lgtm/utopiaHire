"""Introduce FairLaunch onboarding models

Revision ID: 20241110_07_fairlaunch_onboarding
Revises: 20241109_06_data_privacy
Create Date: 2025-11-10 00:00:00
"""

from __future__ import annotations

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = "20241110_07_fairlaunch_onboarding"
down_revision = "20241109_06_data_privacy"
branch_labels = None
depends_on = None

STAGE_ENUM_VALUES = (
    "foundations",
    "story_strengths",
    "experience_builder",
    "market_targeting",
    "readiness_snapshot",
    "consent_launch",
)


def upgrade() -> None:
    bind = op.get_bind()
    onboarding_stage_enum = sa.Enum(*STAGE_ENUM_VALUES, name="onboarding_stage_enum")
    onboarding_stage_enum.create(bind, checkfirst=True)
    if bind.dialect.name == "postgresql":
        enum_for_columns = postgresql.ENUM(*STAGE_ENUM_VALUES, name="onboarding_stage_enum", create_type=False)
    else:
        enum_for_columns = sa.Enum(*STAGE_ENUM_VALUES, name="onboarding_stage_enum")

    op.add_column(
        "users",
        sa.Column("onboarding_stage", enum_for_columns.copy(), nullable=True),
    )
    op.add_column(
        "users",
        sa.Column(
            "onboarding_completed",
            sa.Boolean(),
            nullable=False,
            server_default=sa.false(),
        ),
    )
    op.add_column(
        "users",
        sa.Column("onboarding_completed_at", sa.DateTime(), nullable=True),
    )

    op.create_table(
        "onboarding_progress",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("user_id", sa.Integer(), nullable=False),
    sa.Column("current_stage", enum_for_columns.copy(), nullable=False),
    sa.Column("last_completed_stage", enum_for_columns.copy(), nullable=True),
        sa.Column(
            "completed_stages",
            sa.JSON(),
            nullable=False,
        ),
        sa.Column(
            "responses",
            sa.JSON(),
            nullable=False,
        ),
        sa.Column(
            "is_complete",
            sa.Boolean(),
            nullable=False,
            server_default=sa.false(),
        ),
        sa.Column("completed_at", sa.DateTime(), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(),
            nullable=False,
            server_default=sa.text("CURRENT_TIMESTAMP"),
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(),
            nullable=False,
            server_default=sa.text("CURRENT_TIMESTAMP"),
        ),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.UniqueConstraint("user_id"),
    )
    op.create_index(
        "ix_onboarding_progress_user_id",
        "onboarding_progress",
        ["user_id"],
    )


def downgrade() -> None:
    bind = op.get_bind()

    op.drop_index("ix_onboarding_progress_user_id", table_name="onboarding_progress")
    op.drop_table("onboarding_progress")

    op.drop_column("users", "onboarding_stage")
    op.drop_column("users", "onboarding_completed")
    op.drop_column("users", "onboarding_completed_at")

    onboarding_stage_enum = sa.Enum(*STAGE_ENUM_VALUES, name="onboarding_stage_enum")
    onboarding_stage_enum.drop(bind, checkfirst=True)
