"""Backfill region enum and enforce canonical values

Revision ID: 20251110_08_region_enum_fix
Revises: 20241110_07_fairlaunch_onboarding
Create Date: 2025-11-10 04:30:00
"""

from __future__ import annotations

from alembic import op
import sqlalchemy as sa
from sqlalchemy import text
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = "20251110_08_region_enum_fix"
down_revision = "20241110_07_fairlaunch_onboarding"
branch_labels = None
depends_on = None

# Canonical enum order is shared between Postgres enum creation and data repair.
REGION_ENUM_VALUES = (
    "Africa",
    "MENA",
    "Europe",
    "Asia",
    "North America",
    "South America",
    "Oceania",
)

# Values that previously existed in the enum before we standardised on title case.
LEGACY_REGION_VALUES = (
    "africa",
    "mena",
    "europe",
    "asia",
    "north_america",
    "south_america",
    "oceania",
)

LEGACY_TO_CANONICAL_MAP = {
    "africa": "Africa",
    "mena": "MENA",
    "europe": "Europe",
    "asia": "Asia",
    "north_america": "North America",
    "south_america": "South America",
    "oceania": "Oceania",
}

# Known region aliases we have seen in historical data. Values are normalised before the enum cast runs.
REGION_ALIAS_MAP = {
    "Africa": ("africa", "AFRICA", "Africa"),
    "MENA": ("mena", "MENA", "middle east", "middle-east"),
    "Europe": ("europe", "EUROPE", "Europe"),
    "Asia": ("asia", "ASIA", "Asia"),
    "North America": ("north america", "north-america", "na", "North America"),
    "South America": ("south america", "south-america", "sa", "South America"),
    "Oceania": ("oceania", "australia", "anz", "Oceania"),
}


def upgrade() -> None:
    bind = op.get_bind()
    dialect = bind.dialect.name

    # For Postgres we make sure the enum type exists and the column uses it; other backends already store text.
    if dialect == "postgresql":
        # Step 1: temporarily cast the column back to TEXT so we can recreate the enum type safely.
        bind.execute(
            text(
                """
                ALTER TABLE users
                ALTER COLUMN region TYPE TEXT
                USING region::text
                """
            )
        )

        # Step 2: drop the legacy enum type if it exists.
        bind.execute(text("DROP TYPE IF EXISTS region_enum CASCADE"))

        # Step 3: create the canonical enum definition.
        enum_type = postgresql.ENUM(*REGION_ENUM_VALUES, name="region_enum")
        enum_type.create(bind, checkfirst=False)

        # Step 4: normalise historic data while the column is TEXT.
        for canonical, aliases in REGION_ALIAS_MAP.items():
            stmt = text(
                """
                UPDATE users
                SET region = :canonical
                WHERE region = :alias
                """
            )
            for alias in aliases:
                bind.execute(stmt.bindparams(canonical=canonical, alias=alias))

        # Step 5: convert any lingering legacy enum tokens (lowercase/underscored) into canonical names.
        for legacy_token, canonical in LEGACY_TO_CANONICAL_MAP.items():
            bind.execute(
                text(
                    """
                    UPDATE users
                    SET region = :canonical
                    WHERE region = :legacy
                    """
                ).bindparams(canonical=canonical, legacy=legacy_token)
            )

        # Step 6: finally, cast the column back to the enum.
        bind.execute(
            text(
                """
                ALTER TABLE users
                ALTER COLUMN region TYPE region_enum
                USING region::region_enum
                """
            )
        )


def downgrade() -> None:
    bind = op.get_bind()
    dialect = bind.dialect.name

    if dialect == "postgresql":
        # Reverse the upgrade: convert to TEXT, drop the canonical enum, recreate the legacy enum, and cast back.
        bind.execute(
            text(
                """
                ALTER TABLE users
                ALTER COLUMN region TYPE TEXT
                USING region::text
                """
            )
        )

        bind.execute(text("DROP TYPE IF EXISTS region_enum CASCADE"))

        legacy_enum = postgresql.ENUM(*LEGACY_REGION_VALUES, name="region_enum")
        legacy_enum.create(bind, checkfirst=False)

        # Normalise values to the legacy tokens before casting.
        stmt = text(
            """
            UPDATE users
            SET region = :legacy
            WHERE region = :canonical
            """
        )
        for legacy, canonical in LEGACY_TO_CANONICAL_MAP.items():
            bind.execute(stmt.bindparams(legacy=legacy, canonical=canonical))

        bind.execute(
            text(
                """
                ALTER TABLE users
                ALTER COLUMN region TYPE region_enum
                USING region::region_enum
                """
            )
        )
