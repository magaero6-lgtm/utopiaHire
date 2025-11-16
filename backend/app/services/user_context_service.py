"""
User Context Service

Centralized service for retrieving complete user context from UserProfile.
Replaces fragmented OnboardingProgress JSON parsing across all services.

Benefits:
- Single query instead of multiple JSON parses
- Consistent context across all AI features
- Type-safe with Python dataclasses
- Easy to extend with new context fields
"""
from dataclasses import dataclass
from typing import List, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from ..models.user_profile import UserProfile, ExperienceLevel, WorkArrangement
from ..models.user import User, RegionEnum


@dataclass
class UserContext:
    """
    Complete user context for AI features.
    
    Single source of truth for:
    - Resume generation
    - Interview preparation
    - Project recommendations
    - Job matching
    - Insights generation
    """
    
    # Identity
    user_id: int
    email: str
    region: RegionEnum
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    
    # Career Information
    target_role: Optional[str] = None
    experience_level: Optional[ExperienceLevel] = None
    years_experience: int = 0
    
    # Skills & Strengths
    technical_skills: List[str] = None
    key_strengths: List[str] = None
    career_story: Optional[str] = None
    unique_value_proposition: Optional[str] = None
    
    # Market Preferences
    target_industries: List[str] = None
    work_arrangement: Optional[WorkArrangement] = None
    preferred_locations: List[str] = None
    min_salary: Optional[int] = None
    max_salary: Optional[int] = None
    currency: str = "USD"
    
    # Readiness
    readiness_score: Optional[int] = None
    resume_ready: bool = False
    portfolio_ready: bool = False
    interview_ready: bool = False
    
    # Completeness
    profile_completeness: int = 0
    
    def __post_init__(self):
        """Ensure lists are initialized"""
        if self.technical_skills is None:
            self.technical_skills = []
        if self.key_strengths is None:
            self.key_strengths = []
        if self.target_industries is None:
            self.target_industries = []
        if self.preferred_locations is None:
            self.preferred_locations = []
    
    # Convenience Properties
    
    @property
    def full_name(self) -> str:
        """Get full name or email fallback"""
        if self.first_name and self.last_name:
            return f"{self.first_name} {self.last_name}"
        elif self.first_name:
            return self.first_name
        return self.email.split("@")[0]
    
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
    def is_intermediate(self) -> bool:
        """Check if user is intermediate level (3-5 years)"""
        return self.experience_level == ExperienceLevel.INTERMEDIATE
    
    @property
    def is_technical_role(self) -> bool:
        """Check if target role is technical"""
        if not self.target_role:
            return False
        
        technical_keywords = [
            "engineer", "developer", "programmer", "architect",
            "scientist", "analyst", "devops", "sre", "qa", "test",
            "data", "ml", "ai", "software", "backend", "frontend",
            "fullstack", "full-stack", "mobile", "web"
        ]
        role_lower = self.target_role.lower()
        return any(keyword in role_lower for keyword in technical_keywords)
    
    @property
    def wants_remote(self) -> bool:
        """Check if user wants remote work"""
        return self.work_arrangement in [
            WorkArrangement.REMOTE,
            WorkArrangement.FLEXIBLE
        ]
    
    @property
    def experience_description(self) -> str:
        """Human-readable experience level"""
        if self.experience_level:
            return self.experience_level.value
        elif self.years_experience > 0:
            return f"{self.years_experience} years"
        return "Entry level"
    
    @property
    def skills_summary(self) -> str:
        """Comma-separated skills (first 5)"""
        if not self.technical_skills:
            return "No skills listed"
        
        skills = self.technical_skills[:5]
        result = ", ".join(skills)
        
        if len(self.technical_skills) > 5:
            remaining = len(self.technical_skills) - 5
            result += f" (+{remaining} more)"
        
        return result
    
    @property
    def salary_range_formatted(self) -> Optional[str]:
        """Formatted salary range"""
        if not self.min_salary or not self.max_salary:
            return None
        
        return f"${self.min_salary:,} - ${self.max_salary:,} {self.currency}"


class UserContextService:
    """Service for retrieving complete user context"""
    
    @staticmethod
    async def get_context(user_id: int, db: AsyncSession) -> Optional[UserContext]:
        """
        Get complete user context in a single query.
        
        Replaces:
        - Multiple OnboardingProgress.responses JSON parses
        - Scattered user data queries
        - Repeated extraction logic
        
        With:
        - Single SQL query
        - Type-safe dataclass
        - Consistent context across features
        
        Args:
            user_id: User ID
            db: Database session
        
        Returns:
            UserContext with all profile data, or None if user not found
        
        Example:
            ```python
            context = await UserContextService.get_context(user_id, db)
            if context:
                print(f"Role: {context.target_role}")
                print(f"Skills: {context.skills_summary}")
                print(f"Experience: {context.experience_description}")
            ```
        """
        # Single query with join
        result = await db.execute(
            select(User, UserProfile)
            .outerjoin(UserProfile, User.id == UserProfile.user_id)
            .where(User.id == user_id)
        )
        row = result.first()
        
        if not row:
            return None
        
        user, profile = row
        
        # Build context from user + profile
        return UserContext(
            # Identity
            user_id=user.id,
            email=user.email,
            region=user.region,
            first_name=user.first_name,
            last_name=user.last_name,
            
            # Career (from profile, fallback to defaults)
            target_role=profile.target_role if profile else None,
            experience_level=profile.experience_level if profile else None,
            years_experience=profile.years_experience if profile else 0,
            
            # Skills & Strengths
            technical_skills=profile.technical_skills if profile else [],
            key_strengths=profile.key_strengths if profile else [],
            career_story=profile.career_story if profile else None,
            unique_value_proposition=profile.unique_value_proposition if profile else None,
            
            # Market Preferences
            target_industries=profile.target_industries if profile else [],
            work_arrangement=profile.work_arrangement if profile else None,
            preferred_locations=profile.preferred_locations if profile else [],
            min_salary=profile.min_salary if profile else None,
            max_salary=profile.max_salary if profile else None,
            currency=profile.currency if profile else "USD",
            
            # Readiness
            readiness_score=profile.readiness_score if profile else None,
            resume_ready=profile.resume_ready if profile else False,
            portfolio_ready=profile.portfolio_ready if profile else False,
            interview_ready=profile.interview_ready if profile else False,
            
            # Completeness
            profile_completeness=profile.profile_completeness if profile else 0,
        )
    
    @staticmethod
    async def get_context_from_user(user: User, db: AsyncSession) -> Optional[UserContext]:
        """
        Get context from User object (when you already have the user).
        
        Args:
            user: User object
            db: Database session
        
        Returns:
            UserContext
        """
        return await UserContextService.get_context(user.id, db)
    
    @staticmethod
    async def refresh_context(user_id: int, db: AsyncSession) -> Optional[UserContext]:
        """
        Refresh context by re-extracting from onboarding.
        
        Useful after onboarding updates.
        
        Args:
            user_id: User ID
            db: Database session
        
        Returns:
            Updated UserContext
        """
        from .profile_extraction_service import ProfileExtractionService
        
        # Update profile from onboarding
        await ProfileExtractionService.update_from_onboarding(user_id, db)
        
        # Return fresh context
        return await UserContextService.get_context(user_id, db)
