"""data consent controls and history tables

Revision ID: 20241109_06_data_privacy
Revises: 20241106_05_user_settings_and_interviews
Create Date: 2025-11-09
"""

from __future__ import annotations

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = "20241109_06_data_privacy"
down_revision = "20241106_05_user_settings_and_interviews"
branch_labels = None
depends_on = None


def upgrade() -> None:
    bind = op.get_bind()

    # Guard against partially applied migrations where a column may already exist.
    def _column_exists(table_name: str, column_name: str) -> bool:
        if bind.dialect.name == "sqlite":
            result = bind.exec_driver_sql(f'PRAGMA table_info("{table_name}")')
            return any(row[1] == column_name for row in result)
        inspector = sa.inspect(bind)
        columns = inspector.get_columns(table_name)
        return any(col["name"] == column_name for col in columns)

    def _ensure_boolean_column(column: sa.Column) -> None:
        if not _column_exists("user_settings", column.name):
            op.add_column("user_settings", column)

    def _table_exists(table_name: str) -> bool:
        if bind.dialect.name == "sqlite":
            result = bind.exec_driver_sql(
                "SELECT name FROM sqlite_master WHERE type='table' AND name=:name",
                {"name": table_name},
            )
            return result.first() is not None
        inspector = sa.inspect(bind)
        return inspector.has_table(table_name)

    def _index_exists(table_name: str, index_name: str) -> bool:
        if bind.dialect.name == "sqlite":
            result = bind.exec_driver_sql(f'PRAGMA index_list("{table_name}")')
            return any(row[1] == index_name for row in result)
        inspector = sa.inspect(bind)
        indexes = inspector.get_indexes(table_name)
        return any(index["name"] == index_name for index in indexes)

    _ensure_boolean_column(
        sa.Column("store_resume_history", sa.Boolean(), nullable=False, server_default=sa.false())
    )
    _ensure_boolean_column(
        sa.Column("store_interview_history", sa.Boolean(), nullable=False, server_default=sa.false())
    )
    _ensure_boolean_column(
        sa.Column("store_job_matches", sa.Boolean(), nullable=False, server_default=sa.false())
    )
    _ensure_boolean_column(
        sa.Column("store_portfolio_projects", sa.Boolean(), nullable=False, server_default=sa.false())
    )
    _ensure_boolean_column(
        sa.Column("store_footprint_scans", sa.Boolean(), nullable=False, server_default=sa.false())
    )

    if not _table_exists("footprint_scans"):
        op.create_table(
            "footprint_scans",
            sa.Column("id", sa.Integer(), primary_key=True),
            sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
            sa.Column("target", sa.Text(), nullable=False),
            sa.Column("platform", sa.String(length=120), nullable=True),
            sa.Column("severity", sa.String(length=32), nullable=False),
            sa.Column("issues", sa.JSON(), nullable=False),
            sa.Column("recommendations", sa.JSON(), nullable=False),
            sa.Column("created_at", sa.DateTime(), nullable=False, server_default=sa.func.now()),
        )
    if not _index_exists("footprint_scans", "ix_footprint_scans_user_id"):
        op.create_index("ix_footprint_scans_user_id", "footprint_scans", ["user_id"], unique=False)
    if not _index_exists("footprint_scans", "ix_footprint_scans_created_at"):
        op.create_index("ix_footprint_scans_created_at", "footprint_scans", ["created_at"], unique=False)

    if not _table_exists("portfolio_project_plans"):
        op.create_table(
            "portfolio_project_plans",
            sa.Column("id", sa.Integer(), primary_key=True),
            sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
            sa.Column("mode", sa.String(length=32), nullable=False),
            sa.Column("title", sa.String(length=255), nullable=False),
            sa.Column("description", sa.Text(), nullable=True),
            sa.Column("tech_stack", sa.JSON(), nullable=False),
            sa.Column("difficulty", sa.String(length=64), nullable=True),
            sa.Column("outcome", sa.String(length=255), nullable=True),
            sa.Column("steps", sa.JSON(), nullable=False),
            sa.Column("tips", sa.JSON(), nullable=False),
            sa.Column("created_at", sa.DateTime(), nullable=False, server_default=sa.func.now()),
        )
    if not _index_exists("portfolio_project_plans", "ix_portfolio_project_plans_user_id"):
        op.create_index("ix_portfolio_project_plans_user_id", "portfolio_project_plans", ["user_id"], unique=False)
    if not _index_exists("portfolio_project_plans", "ix_portfolio_project_plans_created_at"):
        op.create_index(
            "ix_portfolio_project_plans_created_at", "portfolio_project_plans", ["created_at"], unique=False
        )

    if not _table_exists("job_match_history"):
        op.create_table(
            "job_match_history",
            sa.Column("id", sa.Integer(), primary_key=True),
            sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
            sa.Column("skills", sa.JSON(), nullable=False),
            sa.Column("region", sa.String(length=120), nullable=False),
            sa.Column("results", sa.JSON(), nullable=False),
            sa.Column("created_at", sa.DateTime(), nullable=False, server_default=sa.func.now()),
        )
    if not _index_exists("job_match_history", "ix_job_match_history_user_id"):
        op.create_index("ix_job_match_history_user_id", "job_match_history", ["user_id"], unique=False)
    if not _index_exists("job_match_history", "ix_job_match_history_created_at"):
        op.create_index("ix_job_match_history_created_at", "job_match_history", ["created_at"], unique=False)
def downgrade() -> None:
    op.drop_index("ix_job_match_history_created_at", table_name="job_match_history")
    op.drop_index("ix_job_match_history_user_id", table_name="job_match_history")
    op.drop_table("job_match_history")

    op.drop_index("ix_portfolio_project_plans_created_at", table_name="portfolio_project_plans")
    op.drop_index("ix_portfolio_project_plans_user_id", table_name="portfolio_project_plans")
    op.drop_table("portfolio_project_plans")

    op.drop_index("ix_footprint_scans_created_at", table_name="footprint_scans")
    op.drop_index("ix_footprint_scans_user_id", table_name="footprint_scans")
    op.drop_table("footprint_scans")

    op.drop_column("user_settings", "store_footprint_scans")
    op.drop_column("user_settings", "store_portfolio_projects")
    op.drop_column("user_settings", "store_job_matches")
    op.drop_column("user_settings", "store_interview_history")
    op.drop_column("user_settings", "store_resume_history")
