"""
UserProfile Model

Flattened, queryable representation of user profile data extracted from onboarding.
Replaces JSON parsing with SQL queries for better performance and analytics.
"""
from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import TYPE_CHECKING, List, Optional

from sqlalchemy import (
    ARRAY,
    DateTime,
    Enum as SQLEnum,
    ForeignKey,
    Integer,
    String,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ..db.base_class import Base

if TYPE_CHECKING:
    from .user import User


class ExperienceLevel(str, Enum):
    """Years of experience levels"""
    ENTRY = "Entry Level"  # 0-1 years
    JUNIOR = "Junior"  # 1-3 years
    INTERMEDIATE = "Intermediate"  # 3-5 years
    SENIOR = "Senior"  # 5-8 years
    LEAD = "Lead"  # 8-12 years
    PRINCIPAL = "Principal/Staff"  # 12+ years


class WorkArrangement(str, Enum):
    """Preferred work arrangement"""
    REMOTE = "Remote"
    HYBRID = "Hybrid"
    ONSITE = "On-site"
    FLEXIBLE = "Flexible"


class UserProfile(Base):
    """
    Normalized user profile data extracted from onboarding responses.
    
    Benefits:
    - Single SQL query instead of JSON parsing
    - Indexed fields for fast filtering
    - Enables analytics queries
    - Supports job matching algorithms
    """
    __tablename__ = "user_profiles"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        unique=True,
        nullable=False,
        index=True
    )
    
    # Career Information (from foundations + experience_builder)
    target_role: Mapped[Optional[str]] = mapped_column(
        String(200), nullable=True, index=True,
        comment="Primary job title they're targeting (e.g., 'Software Engineer', 'Data Scientist')"
    )
    experience_level: Mapped[Optional[ExperienceLevel]] = mapped_column(
        SQLEnum(ExperienceLevel, name="experience_level_enum"),
        nullable=True,
        index=True,
        comment="Overall experience level"
    )
    years_experience: Mapped[Optional[int]] = mapped_column(
        Integer,
        nullable=True,
        comment="Total years of professional experience"
    )
    
    # Technical Skills (from experience_builder)
    technical_skills: Mapped[Optional[List[str]]] = mapped_column(
        ARRAY(String),
        nullable=True,
        comment="List of validated technical skills (Python, React, AWS, etc.)"
    )
    skill_count: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=False,
        comment="Cached count of technical_skills for quick filtering"
    )
    
    # Strengths & Story (from story_strengths)
    key_strengths: Mapped[Optional[List[str]]] = mapped_column(
        ARRAY(String),
        nullable=True,
        comment="Top 3-5 professional strengths"
    )
    career_story: Mapped[Optional[str]] = mapped_column(
        Text,
        nullable=True,
        comment="User's career narrative (150-300 words)"
    )
    unique_value_proposition: Mapped[Optional[str]] = mapped_column(
        Text,
        nullable=True,
        comment="What makes them stand out (1-2 sentences)"
    )
    
    # Market Preferences (from market_targeting)
    target_industries: Mapped[Optional[List[str]]] = mapped_column(
        ARRAY(String),
        nullable=True,
        comment="Preferred industries (Fintech, Healthcare, EdTech, etc.)"
    )
    work_arrangement: Mapped[Optional[WorkArrangement]] = mapped_column(
        SQLEnum(WorkArrangement, name="work_arrangement_enum"),
        nullable=True,
        comment="Remote, Hybrid, On-site, or Flexible"
    )
    preferred_locations: Mapped[Optional[List[str]]] = mapped_column(
        ARRAY(String),
        nullable=True,
        comment="Cities/countries they want to work in"
    )
    
    # Compensation (from market_targeting)
    min_salary: Mapped[Optional[int]] = mapped_column(
        Integer,
        nullable=True,
        comment="Minimum acceptable salary (annual, USD)"
    )
    max_salary: Mapped[Optional[int]] = mapped_column(
        Integer,
        nullable=True,
        comment="Maximum target salary (annual, USD)"
    )
    currency: Mapped[Optional[str]] = mapped_column(
        String(3),
        default="USD",
        nullable=True,
        comment="Currency code (USD, EUR, GBP, etc.)"
    )
    
    # Readiness Indicators (from readiness_snapshot)
    readiness_score: Mapped[Optional[int]] = mapped_column(
        Integer,
        nullable=True,
        comment="Job search readiness score (0-100)"
    )
    resume_ready: Mapped[bool] = mapped_column(
        default=False,
        nullable=False,
        comment="Has uploaded and reviewed resume"
    )
    portfolio_ready: Mapped[bool] = mapped_column(
        default=False,
        nullable=False,
        comment="Has portfolio projects ready to show"
    )
    interview_ready: Mapped[bool] = mapped_column(
        default=False,
        nullable=False,
        comment="Practiced interview questions"
    )
    
    # Profile Completeness
    profile_completeness: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=False,
        comment="Overall profile completeness (0-100%)"
    )
    
    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.utcnow,
        nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
        nullable=False
    )
    
    # Relationships
    user: Mapped["User"] = relationship(
        "User",
        back_populates="profile",
        lazy="joined"
    )
    
    def calculate_completeness(self) -> int:
        """
        Calculate profile completeness score (0-100).
        
        Weighted factors:
        - Basic info (20%): target_role, experience_level
        - Skills (25%): technical_skills count
        - Story (20%): career_story, key_strengths
        - Market (20%): industries, work_arrangement, salary range
        - Readiness (15%): readiness indicators
        """
        score = 0
        
        # Basic info (20 points)
        if self.target_role:
            score += 10
        if self.experience_level:
            score += 10
        
        # Skills (25 points)
        if self.technical_skills:
            skill_count = len(self.technical_skills)
            if skill_count >= 5:
                score += 25
            elif skill_count >= 3:
                score += 20
            elif skill_count >= 1:
                score += 15
        
        # Story (20 points)
        if self.career_story and len(self.career_story) > 100:
            score += 10
        if self.key_strengths and len(self.key_strengths) >= 3:
            score += 10
        
        # Market (20 points)
        if self.target_industries and len(self.target_industries) > 0:
            score += 7
        if self.work_arrangement:
            score += 6
        if self.min_salary and self.max_salary:
            score += 7
        
        # Readiness (15 points)
        readiness_count = sum([
            self.resume_ready,
            self.portfolio_ready,
            self.interview_ready
        ])
        score += readiness_count * 5
        
        return min(score, 100)
    
    @property
    def is_complete(self) -> bool:
        """Profile is complete if >= 80% filled"""
        return self.profile_completeness >= 80
    
    @property
    def is_junior(self) -> bool:
        """Check if user is junior level (0-3 years)"""
        return self.experience_level in [
            ExperienceLevel.ENTRY,
            ExperienceLevel.JUNIOR
        ]
    
    @property
    def is_senior(self) -> bool:
        """Check if user is senior+ level (5+ years)"""
        return self.experience_level in [
            ExperienceLevel.SENIOR,
            ExperienceLevel.LEAD,
            ExperienceLevel.PRINCIPAL
        ]
    
    @property
    def is_technical_role(self) -> bool:
        """Check if target role is technical"""
        if not self.target_role:
            return False
        
        technical_keywords = [
            "engineer", "developer", "programmer", "architect",
            "scientist", "analyst", "devops", "sre", "qa", "test"
        ]
        role_lower = self.target_role.lower()
        return any(keyword in role_lower for keyword in technical_keywords)
    
    def __repr__(self) -> str:
        return (
            f"UserProfile(id={self.id}, user_id={self.user_id}, "
            f"target_role='{self.target_role}', "
            f"experience_level={self.experience_level}, "
            f"completeness={self.profile_completeness}%)"
        )
