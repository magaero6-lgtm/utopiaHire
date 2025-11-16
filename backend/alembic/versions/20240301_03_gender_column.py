"""Add gender column

Revision ID: 20240301_03
Revises: 20240201_02
Create Date: 2025-10-20 00:20:00

"""
from __future__ import annotations

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = "20240301_03"
down_revision = "20240201_02"
branch_labels = None
depends_on = None


def upgrade() -> None:
    gender_enum = sa.Enum(
        "Male",
        "Female",
        "Non-binary",
        "Prefer not to say",
        "Other",
        name="gender_enum",
    )
    gender_enum.create(op.get_bind(), checkfirst=True)
    bind = op.get_bind()
    inspector = sa.inspect(bind)
    existing_columns = {col["name"] for col in inspector.get_columns("users")}
    if "gender" not in existing_columns:
        op.add_column("users", sa.Column("gender", gender_enum, nullable=True))


def downgrade() -> None:
    op.drop_column("users", "gender")
    sa.Enum(name="gender_enum").drop(op.get_bind(), checkfirst=True)
