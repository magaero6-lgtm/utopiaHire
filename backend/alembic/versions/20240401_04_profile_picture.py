"""Add profile_picture_url to users table

Revision ID: 20240401_04
Revises: 20240301_03
Create Date: 2024-04-01 00:00:00.000000

"""
from __future__ import annotations

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = "20240401_04"
down_revision = "20240301_03"
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Add profile_picture_url column to users table
    bind = op.get_bind()
    inspector = sa.inspect(bind)
    existing_columns = {col["name"] for col in inspector.get_columns("users")}
    if "profile_picture_url" not in existing_columns:
        op.add_column('users', sa.Column('profile_picture_url', sa.String(512), nullable=True))


def downgrade() -> None:
    # Remove profile_picture_url column from users table
    op.drop_column('users', 'profile_picture_url')
