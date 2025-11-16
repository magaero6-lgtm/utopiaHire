"""Align saved_jobs and resume_history tables with application models

Revision ID: 20251110_09_saved_jobs_columns
Revises: 20251110_08_region_enum_fix
Create Date: 2025-11-10 21:45:00
"""

from __future__ import annotations

from alembic import op
from sqlalchemy import text

# revision identifiers, used by Alembic.
revision = "20251110_09_saved_jobs_columns"
down_revision = "20251110_08_region_enum_fix"
branch_labels = None
depends_on = None


def upgrade() -> None:
    bind = op.get_bind()
    dialect = bind.dialect.name

    if dialect != "postgresql":
        return

    # saved_jobs: rename saved_at -> created_at if needed
    bind.execute(
        text(
            """
            DO $$
            BEGIN
                IF EXISTS (
                    SELECT 1 FROM information_schema.columns
                    WHERE table_name = 'saved_jobs' AND column_name = 'saved_at'
                ) THEN
                    IF NOT EXISTS (
                        SELECT 1 FROM information_schema.columns
                        WHERE table_name = 'saved_jobs' AND column_name = 'created_at'
                    ) THEN
                        EXECUTE 'ALTER TABLE saved_jobs RENAME COLUMN saved_at TO created_at';
                    ELSE
                        EXECUTE 'UPDATE saved_jobs SET created_at = COALESCE(created_at, saved_at)';
                        EXECUTE 'ALTER TABLE saved_jobs DROP COLUMN saved_at';
                    END IF;
                END IF;
            END
            $$;
            """
        )
    )

    bind.execute(text("ALTER TABLE saved_jobs ADD COLUMN IF NOT EXISTS location VARCHAR(255);"))
    bind.execute(text("ALTER TABLE saved_jobs ADD COLUMN IF NOT EXISTS url VARCHAR(500);"))
    bind.execute(text("ALTER TABLE saved_jobs ADD COLUMN IF NOT EXISTS metadata TEXT;"))

    bind.execute(text("ALTER TABLE saved_jobs ADD COLUMN IF NOT EXISTS created_at TIMESTAMP WITHOUT TIME ZONE;"))
    bind.execute(text("UPDATE saved_jobs SET created_at = COALESCE(created_at, timezone('UTC', now()));"))
    bind.execute(text("ALTER TABLE saved_jobs ALTER COLUMN created_at SET DEFAULT timezone('UTC', now());"))
    bind.execute(text("ALTER TABLE saved_jobs ALTER COLUMN created_at SET NOT NULL;"))

    # resume_history: harmonise columns
    bind.execute(
        text(
            """
            DO $$
            BEGIN
                IF EXISTS (
                    SELECT 1 FROM information_schema.columns
                    WHERE table_name = 'resume_history' AND column_name = 'filename'
                ) THEN
                    IF NOT EXISTS (
                        SELECT 1 FROM information_schema.columns
                        WHERE table_name = 'resume_history' AND column_name = 'original_filename'
                    ) THEN
                        EXECUTE 'ALTER TABLE resume_history ADD COLUMN original_filename VARCHAR(255)';
                    END IF;
                    EXECUTE 'UPDATE resume_history SET original_filename = COALESCE(original_filename, filename)';
                    EXECUTE 'ALTER TABLE resume_history DROP COLUMN filename';
                ELSE
                    IF NOT EXISTS (
                        SELECT 1 FROM information_schema.columns
                        WHERE table_name = 'resume_history' AND column_name = 'original_filename'
                    ) THEN
                        EXECUTE 'ALTER TABLE resume_history ADD COLUMN original_filename VARCHAR(255)';
                    END IF;
                END IF;
            END
            $$;
            """
        )
    )

    bind.execute(
        text(
            """
            DO $$
            BEGIN
                IF EXISTS (
                    SELECT 1 FROM information_schema.columns
                    WHERE table_name = 'resume_history' AND column_name = 'upload_date'
                ) THEN
                    IF NOT EXISTS (
                        SELECT 1 FROM information_schema.columns
                        WHERE table_name = 'resume_history' AND column_name = 'created_at'
                    ) THEN
                        EXECUTE 'ALTER TABLE resume_history RENAME COLUMN upload_date TO created_at';
                    ELSE
                        EXECUTE 'UPDATE resume_history SET created_at = COALESCE(created_at, upload_date)';
                        EXECUTE 'ALTER TABLE resume_history DROP COLUMN upload_date';
                    END IF;
                END IF;
            END
            $$;
            """
        )
    )

    bind.execute(text("ALTER TABLE resume_history ADD COLUMN IF NOT EXISTS skills_detected TEXT;"))
    bind.execute(text("UPDATE resume_history SET skills_detected = COALESCE(skills_detected, '')"))
    bind.execute(text("ALTER TABLE resume_history ALTER COLUMN skills_detected SET DEFAULT ''"))
    bind.execute(text("ALTER TABLE resume_history ALTER COLUMN skills_detected SET NOT NULL"))

    bind.execute(text("ALTER TABLE resume_history ADD COLUMN IF NOT EXISTS suggestions TEXT;"))
    bind.execute(
        text(
            """
            UPDATE resume_history
            SET suggestions = COALESCE(suggestions, feedback, '')
            """
        )
    )
    bind.execute(text("ALTER TABLE resume_history ALTER COLUMN suggestions SET DEFAULT ''"))
    bind.execute(text("ALTER TABLE resume_history ALTER COLUMN suggestions SET NOT NULL"))

    bind.execute(text("ALTER TABLE resume_history ADD COLUMN IF NOT EXISTS rewritten_summary TEXT;"))
    bind.execute(text("UPDATE resume_history SET rewritten_summary = COALESCE(rewritten_summary, '')"))
    bind.execute(text("ALTER TABLE resume_history ALTER COLUMN rewritten_summary SET DEFAULT ''"))
    bind.execute(text("ALTER TABLE resume_history ALTER COLUMN rewritten_summary SET NOT NULL"))

    bind.execute(text("ALTER TABLE resume_history ADD COLUMN IF NOT EXISTS content_excerpt TEXT;"))

    bind.execute(text("ALTER TABLE resume_history ADD COLUMN IF NOT EXISTS created_at TIMESTAMP WITHOUT TIME ZONE;"))
    bind.execute(text("UPDATE resume_history SET created_at = COALESCE(created_at, timezone('UTC', now()));"))
    bind.execute(text("ALTER TABLE resume_history ALTER COLUMN created_at SET DEFAULT timezone('UTC', now());"))
    bind.execute(text("ALTER TABLE resume_history ALTER COLUMN created_at SET NOT NULL;"))


def downgrade() -> None:
    bind = op.get_bind()
    dialect = bind.dialect.name

    if dialect != "postgresql":
        return

    bind.execute(text("ALTER TABLE saved_jobs DROP COLUMN IF EXISTS metadata;"))
    bind.execute(text("ALTER TABLE saved_jobs DROP COLUMN IF EXISTS url;"))
    bind.execute(text("ALTER TABLE saved_jobs DROP COLUMN IF EXISTS location;"))

    bind.execute(
        text(
            """
            DO $$
            BEGIN
                IF EXISTS (
                    SELECT 1 FROM information_schema.columns
                    WHERE table_name = 'saved_jobs' AND column_name = 'created_at'
                ) THEN
                    IF NOT EXISTS (
                        SELECT 1 FROM information_schema.columns
                        WHERE table_name = 'saved_jobs' AND column_name = 'saved_at'
                    ) THEN
                        EXECUTE 'ALTER TABLE saved_jobs RENAME COLUMN created_at TO saved_at';
                    ELSE
                        EXECUTE 'UPDATE saved_jobs SET saved_at = COALESCE(saved_at, created_at)';
                        EXECUTE 'ALTER TABLE saved_jobs DROP COLUMN created_at';
                    END IF;
                END IF;
            END
            $$;
            """
        )
    )

    bind.execute(text("ALTER TABLE resume_history DROP COLUMN IF EXISTS content_excerpt;"))
    bind.execute(text("ALTER TABLE resume_history DROP COLUMN IF EXISTS rewritten_summary;"))
    bind.execute(text("ALTER TABLE resume_history DROP COLUMN IF EXISTS suggestions;"))
    bind.execute(text("ALTER TABLE resume_history DROP COLUMN IF EXISTS skills_detected;"))

    bind.execute(
        text(
            """
            DO $$
            BEGIN
                IF EXISTS (
                    SELECT 1 FROM information_schema.columns
                    WHERE table_name = 'resume_history' AND column_name = 'created_at'
                ) THEN
                    IF NOT EXISTS (
                        SELECT 1 FROM information_schema.columns
                        WHERE table_name = 'resume_history' AND column_name = 'upload_date'
                    ) THEN
                        EXECUTE 'ALTER TABLE resume_history RENAME COLUMN created_at TO upload_date';
                    ELSE
                        EXECUTE 'UPDATE resume_history SET upload_date = COALESCE(upload_date, created_at)';
                        EXECUTE 'ALTER TABLE resume_history DROP COLUMN created_at';
                    END IF;
                END IF;
            END
            $$;
            """
        )
    )

    bind.execute(
        text(
            """
            DO $$
            BEGIN
                IF NOT EXISTS (
                    SELECT 1 FROM information_schema.columns
                    WHERE table_name = 'resume_history' AND column_name = 'filename'
                ) THEN
                    EXECUTE 'ALTER TABLE resume_history ADD COLUMN filename VARCHAR(255)';
                    EXECUTE 'UPDATE resume_history SET filename = original_filename';
                END IF;
                EXECUTE 'ALTER TABLE resume_history DROP COLUMN IF EXISTS original_filename';
            END
            $$;
            """
        )
    )
