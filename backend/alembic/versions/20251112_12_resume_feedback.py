"""Add resume_feedback table

Revision ID: 20251112_12_resume_feedback
Revises: 20251112_11_user_profile
Create Date: 2025-11-12 14:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = '20251112_12_resume_feedback'
down_revision: Union[str, None] = '20251112_11_user_profile'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Create resume_feedback table"""
    
    # Create SuggestionType enum for PostgreSQL
    conn = op.get_bind()
    if conn.dialect.name == 'postgresql':
        sa.Enum(
            'improvement_tip',
            'risk_flag',
            'skill_highlight',
            'formatting',
            'content',
            'other',
            name='suggestion_type_enum'
        ).create(conn, checkfirst=True)
    
    # Create resume_feedback table
    op.create_table(
        'resume_feedback',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('resume_id', sa.Integer(), nullable=False),
        
        # Suggestion Details
        sa.Column('suggestion_type',
                  (postgresql.ENUM(
                      'improvement_tip', 'risk_flag', 'skill_highlight',
                      'formatting', 'content', 'other',
                      name='suggestion_type_enum',
                      create_type=False
                  ) if conn.dialect.name == 'postgresql' else sa.String(50)),
                  nullable=False,
                  comment="Type of AI suggestion"),
        sa.Column('suggestion_text', sa.Text(), nullable=False,
                  comment="The actual suggestion shown to user"),
        
        # Feedback
        sa.Column('was_helpful', sa.Boolean(), nullable=True,
                  comment="Did user find this helpful? (thumbs up/down)"),
        sa.Column('was_implemented', sa.Boolean(), nullable=True,
                  comment="Did user act on this suggestion?"),
        sa.Column('user_comment', sa.Text(), nullable=True,
                  comment="Optional user comment/reason"),
        
        # Metadata
        sa.Column('created_at', sa.DateTime(), nullable=False,
                  server_default=sa.text('CURRENT_TIMESTAMP')),
        sa.Column('feedback_at', sa.DateTime(), nullable=True,
                  comment="When user provided feedback"),
        
        # Constraints
        sa.PrimaryKeyConstraint('id'),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['resume_id'], ['resume_history.id'], ondelete='CASCADE'),
    )
    
    # Create indexes
    op.create_index('ix_resume_feedback_id', 'resume_feedback', ['id'])
    op.create_index('ix_resume_feedback_user_id', 'resume_feedback', ['user_id'])
    op.create_index('ix_resume_feedback_resume_id', 'resume_feedback', ['resume_id'])
    op.create_index('ix_resume_feedback_suggestion_type', 'resume_feedback', ['suggestion_type'])


def downgrade() -> None:
    """Drop resume_feedback table"""
    
    # Drop indexes
    op.drop_index('ix_resume_feedback_suggestion_type', table_name='resume_feedback')
    op.drop_index('ix_resume_feedback_resume_id', table_name='resume_feedback')
    op.drop_index('ix_resume_feedback_user_id', table_name='resume_feedback')
    op.drop_index('ix_resume_feedback_id', table_name='resume_feedback')
    
    # Drop table
    op.drop_table('resume_feedback')
    
    # Drop enum (PostgreSQL only)
    conn = op.get_bind()
    if conn.dialect.name == 'postgresql':
        sa.Enum(name='suggestion_type_enum').drop(conn, checkfirst=True)
