"""Add profile fields to users

Revision ID: 20240201_02
Revises: 20240101_01
Create Date: 2025-10-20 00:10:00

"""
from __future__ import annotations

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = "20240201_02"
down_revision = "20240101_01"
branch_labels = None
depends_on = None


def upgrade() -> None:
    bind = op.get_bind()
    inspector = sa.inspect(bind)
    existing_columns = {col["name"] for col in inspector.get_columns("users")}

    def _add(column: sa.Column) -> None:
        if column.name not in existing_columns:
            op.add_column("users", column)

    _add(sa.Column("first_name", sa.String(length=120), nullable=True))
    _add(sa.Column("last_name", sa.String(length=120), nullable=True))
    _add(sa.Column("phone", sa.String(length=40), nullable=True))
    _add(sa.Column("location", sa.String(length=255), nullable=True))
    _add(sa.Column("bio", sa.Text(), nullable=True))
    _add(sa.Column("linkedin", sa.String(length=255), nullable=True))
    _add(sa.Column("github", sa.String(length=255), nullable=True))
    _add(sa.Column("portfolio", sa.String(length=255), nullable=True))


def downgrade() -> None:
    op.drop_column("users", "portfolio")
    op.drop_column("users", "github")
    op.drop_column("users", "linkedin")
    op.drop_column("users", "bio")
    op.drop_column("users", "location")
    op.drop_column("users", "phone")
    op.drop_column("users", "last_name")
    op.drop_column("users", "first_name")
