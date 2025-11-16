"""Align analytics table with ORM columns

Revision ID: 20251110_10_analytics_columns
Revises: 20251110_09_saved_jobs_columns
Create Date: 2025-11-10 22:15:00
"""

from __future__ import annotations

from alembic import op
from sqlalchemy import text

# revision identifiers, used by Alembic.
revision = "20251110_10_analytics_columns"
down_revision = "20251110_09_saved_jobs_columns"
branch_labels = None
depends_on = None


def upgrade() -> None:
    bind = op.get_bind()
    if bind.dialect.name != "postgresql":
        return

    statements = [
        # action -> event_type
        """
        DO $$
        BEGIN
            IF EXISTS (
                SELECT 1 FROM information_schema.columns
                WHERE table_name = 'analytics' AND column_name = 'action'
            ) THEN
                IF NOT EXISTS (
                    SELECT 1 FROM information_schema.columns
                    WHERE table_name = 'analytics' AND column_name = 'event_type'
                ) THEN
                    EXECUTE 'ALTER TABLE analytics RENAME COLUMN action TO event_type';
                ELSE
                    EXECUTE 'UPDATE analytics SET event_type = COALESCE(event_type, action)';
                    EXECUTE 'ALTER TABLE analytics DROP COLUMN action';
                END IF;
            END IF;
        END
        $$;
        """,
        # timestamp -> created_at
        """
        DO $$
        BEGIN
            IF EXISTS (
                SELECT 1 FROM information_schema.columns
                WHERE table_name = 'analytics' AND column_name = 'timestamp'
            ) THEN
                IF NOT EXISTS (
                    SELECT 1 FROM information_schema.columns
                    WHERE table_name = 'analytics' AND column_name = 'created_at'
                ) THEN
                    EXECUTE 'ALTER TABLE analytics RENAME COLUMN timestamp TO created_at';
                ELSE
                    EXECUTE 'UPDATE analytics SET created_at = COALESCE(created_at, timestamp)';
                    EXECUTE 'ALTER TABLE analytics DROP COLUMN timestamp';
                END IF;
            END IF;
        END
        $$;
        """,
        # event_metadata -> metadata
        """
        DO $$
        BEGIN
            IF EXISTS (
                SELECT 1 FROM information_schema.columns
                WHERE table_name = 'analytics' AND column_name = 'event_metadata'
            ) THEN
                IF NOT EXISTS (
                    SELECT 1 FROM information_schema.columns
                    WHERE table_name = 'analytics' AND column_name = 'metadata'
                ) THEN
                    EXECUTE 'ALTER TABLE analytics RENAME COLUMN event_metadata TO metadata';
                ELSE
                    EXECUTE 'UPDATE analytics SET metadata = COALESCE(metadata, event_metadata)';
                    EXECUTE 'ALTER TABLE analytics DROP COLUMN event_metadata';
                END IF;
            END IF;
        END
        $$;
        """,
        # ensure key columns exist with defaults
        """
        ALTER TABLE analytics ADD COLUMN IF NOT EXISTS event_type VARCHAR(120);
        UPDATE analytics SET event_type = COALESCE(event_type, 'unknown');
        ALTER TABLE analytics ALTER COLUMN event_type SET DEFAULT 'unknown';
        ALTER TABLE analytics ALTER COLUMN event_type SET NOT NULL;
        """,
        """
        ALTER TABLE analytics ADD COLUMN IF NOT EXISTS metadata TEXT;
        """,
        """
        ALTER TABLE analytics ADD COLUMN IF NOT EXISTS created_at TIMESTAMP WITHOUT TIME ZONE;
        UPDATE analytics SET created_at = COALESCE(created_at, timezone('utc', now()));
        ALTER TABLE analytics ALTER COLUMN created_at SET DEFAULT (timezone('utc', now()));
        ALTER TABLE analytics ALTER COLUMN created_at SET NOT NULL;
        """,
        """
        CREATE INDEX IF NOT EXISTS ix_analytics_event_type ON analytics (event_type);
        """,
        """
        CREATE INDEX IF NOT EXISTS ix_analytics_created_at ON analytics (created_at);
        """,
    ]

    for stmt in statements:
        bind.execute(text(stmt))


def downgrade() -> None:
    bind = op.get_bind()
    if bind.dialect.name != "postgresql":
        return

    statements = [
        "DROP INDEX IF EXISTS ix_analytics_created_at;",
        "DROP INDEX IF EXISTS ix_analytics_event_type;",
        """
        ALTER TABLE analytics DROP COLUMN IF EXISTS created_at;
        """,
        """
        ALTER TABLE analytics DROP COLUMN IF EXISTS metadata;
        """,
        """
        ALTER TABLE analytics DROP COLUMN IF EXISTS event_type;
        """,
        # Restore legacy columns if needed
        """
        DO $$
        BEGIN
            IF NOT EXISTS (
                SELECT 1 FROM information_schema.columns
                WHERE table_name = 'analytics' AND column_name = 'timestamp'
            ) THEN
                ALTER TABLE analytics ADD COLUMN timestamp TIMESTAMP WITHOUT TIME ZONE;
            END IF;
        END
        $$;
        """,
        """
        DO $$
        BEGIN
            IF NOT EXISTS (
                SELECT 1 FROM information_schema.columns
                WHERE table_name = 'analytics' AND column_name = 'action'
            ) THEN
                ALTER TABLE analytics ADD COLUMN action VARCHAR(120);
            END IF;
        END
        $$;
        """,
        """
        DO $$
        BEGIN
            IF NOT EXISTS (
                SELECT 1 FROM information_schema.columns
                WHERE table_name = 'analytics' AND column_name = 'event_metadata'
            ) THEN
                ALTER TABLE analytics ADD COLUMN event_metadata TEXT;
            END IF;
        END
        $$;
        """,
    ]

    for stmt in statements:
        bind.execute(text(stmt))
