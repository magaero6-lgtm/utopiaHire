"""Add user_profiles table

Revision ID: 20251112_11_user_profile
Revises: 20251110_10_analytics_columns
Create Date: 2025-11-12 12:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = '20251112_11_user_profile'
down_revision: Union[str, None] = '20251110_10_analytics_columns'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Create user_profiles table with normalized onboarding data"""
    
    # Create enums for PostgreSQL
    # Check if we're using PostgreSQL
    conn = op.get_bind()
    if conn.dialect.name == 'postgresql':
        # Create ExperienceLevel enum
        sa.Enum(
            'Entry Level',
            'Junior',
            'Intermediate',
            'Senior',
            'Lead',
            'Principal/Staff',
            name='experience_level_enum'
        ).create(conn, checkfirst=True)
        
        # Create WorkArrangement enum
        sa.Enum(
            'Remote',
            'Hybrid',
            'On-site',
            'Flexible',
            name='work_arrangement_enum'
        ).create(conn, checkfirst=True)
    
    # Create user_profiles table
    op.create_table(
        'user_profiles',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        
        # Career Information
        sa.Column('target_role', sa.String(length=200), nullable=True,
                  comment="Primary job title they're targeting"),
        sa.Column('experience_level', 
                  (postgresql.ENUM(
                      'Entry Level', 'Junior', 'Intermediate', 'Senior',
                      'Lead', 'Principal/Staff',
                      name='experience_level_enum',
                      create_type=False
                  ) if conn.dialect.name == 'postgresql' else sa.String(50)),
                  nullable=True,
                  comment="Overall experience level"),
        sa.Column('years_experience', sa.Integer(), nullable=True,
                  comment="Total years of professional experience"),
        
        # Technical Skills
        sa.Column('technical_skills', 
                  postgresql.ARRAY(sa.String()) if conn.dialect.name == 'postgresql' else sa.JSON(),
                  nullable=True,
                  comment="List of validated technical skills"),
        sa.Column('skill_count', sa.Integer(), nullable=False, server_default='0',
                  comment="Cached count of technical_skills"),
        
        # Strengths & Story
        sa.Column('key_strengths',
                  postgresql.ARRAY(sa.String()) if conn.dialect.name == 'postgresql' else sa.JSON(),
                  nullable=True,
                  comment="Top 3-5 professional strengths"),
        sa.Column('career_story', sa.Text(), nullable=True,
                  comment="User's career narrative"),
        sa.Column('unique_value_proposition', sa.Text(), nullable=True,
                  comment="What makes them stand out"),
        
        # Market Preferences
        sa.Column('target_industries',
                  postgresql.ARRAY(sa.String()) if conn.dialect.name == 'postgresql' else sa.JSON(),
                  nullable=True,
                  comment="Preferred industries"),
        sa.Column('work_arrangement',
                (postgresql.ENUM('Remote', 'Hybrid', 'On-site', 'Flexible',
                        name='work_arrangement_enum',
                        create_type=False)
                 if conn.dialect.name == 'postgresql' else sa.String(50)),
                  nullable=True,
                  comment="Remote, Hybrid, On-site, or Flexible"),
        sa.Column('preferred_locations',
                  postgresql.ARRAY(sa.String()) if conn.dialect.name == 'postgresql' else sa.JSON(),
                  nullable=True,
                  comment="Cities/countries they want to work in"),
        
        # Compensation
        sa.Column('min_salary', sa.Integer(), nullable=True,
                  comment="Minimum acceptable salary (annual, USD)"),
        sa.Column('max_salary', sa.Integer(), nullable=True,
                  comment="Maximum target salary (annual, USD)"),
        sa.Column('currency', sa.String(length=3), nullable=True, server_default='USD',
                  comment="Currency code (USD, EUR, GBP, etc.)"),
        
        # Readiness Indicators
        sa.Column('readiness_score', sa.Integer(), nullable=True,
                  comment="Job search readiness score (0-100)"),
        sa.Column('resume_ready', sa.Boolean(), nullable=False, server_default='false',
                  comment="Has uploaded and reviewed resume"),
        sa.Column('portfolio_ready', sa.Boolean(), nullable=False, server_default='false',
                  comment="Has portfolio projects ready to show"),
        sa.Column('interview_ready', sa.Boolean(), nullable=False, server_default='false',
                  comment="Practiced interview questions"),
        
        # Profile Completeness
        sa.Column('profile_completeness', sa.Integer(), nullable=False, server_default='0',
                  comment="Overall profile completeness (0-100%)"),
        
        # Timestamps
        sa.Column('created_at', sa.DateTime(), nullable=False, server_default=sa.text('CURRENT_TIMESTAMP')),
        sa.Column('updated_at', sa.DateTime(), nullable=False, server_default=sa.text('CURRENT_TIMESTAMP')),
        
        # Constraints
        sa.PrimaryKeyConstraint('id'),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
        sa.UniqueConstraint('user_id', name='uq_user_profiles_user_id')
    )
    
    # Create indexes for common queries
    op.create_index('ix_user_profiles_id', 'user_profiles', ['id'])
    op.create_index('ix_user_profiles_user_id', 'user_profiles', ['user_id'])
    op.create_index('ix_user_profiles_target_role', 'user_profiles', ['target_role'])
    op.create_index('ix_user_profiles_experience_level', 'user_profiles', ['experience_level'])


def downgrade() -> None:
    """Drop user_profiles table and enums"""
    
    # Drop indexes
    op.drop_index('ix_user_profiles_experience_level', table_name='user_profiles')
    op.drop_index('ix_user_profiles_target_role', table_name='user_profiles')
    op.drop_index('ix_user_profiles_user_id', table_name='user_profiles')
    op.drop_index('ix_user_profiles_id', table_name='user_profiles')
    
    # Drop table
    op.drop_table('user_profiles')
    
    # Drop enums (PostgreSQL only)
    conn = op.get_bind()
    if conn.dialect.name == 'postgresql':
        sa.Enum(name='experience_level_enum').drop(conn, checkfirst=True)
        sa.Enum(name='work_arrangement_enum').drop(conn, checkfirst=True)
