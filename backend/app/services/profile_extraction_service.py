"""
Profile Extraction Service

Extracts structured UserProfile data from onboarding JSON responses.
Converts fragmented JSON blobs into queryable SQL records.
"""
from typing import Any, Dict, List, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from ..models.user_profile import (
    UserProfile,
    ExperienceLevel,
    WorkArrangement
)
from ..models.onboarding import OnboardingProgress


class ProfileExtractionService:
    """
    Extracts and normalizes user profile data from onboarding responses.
    
    Converts:
    - 6 JSON blobs (onboarding_progress.responses)
    INTO:
    - 1 SQL row (user_profiles table)
    
    Benefits:
    - Single query instead of JSON parsing
    - Indexed fields for fast filtering
    - Enables analytics and reporting
    """
    
    @staticmethod
    async def extract_from_onboarding(
        onboarding: OnboardingProgress,
        db: AsyncSession
    ) -> UserProfile:
        """
        Extract UserProfile from completed onboarding.
        
        Args:
            onboarding: OnboardingProgress with completed responses
            db: Database session
        
        Returns:
            UserProfile: Newly created or updated profile
        """
        responses = onboarding.responses or {}
        
        # Check if profile already exists
        result = await db.execute(
            select(UserProfile).where(UserProfile.user_id == onboarding.user_id)
        )
        profile = result.scalar_one_or_none()
        
        if not profile:
            profile = UserProfile(user_id=onboarding.user_id)
            db.add(profile)
        
        # Extract from each stage
        ProfileExtractionService._extract_foundations(profile, responses)
        ProfileExtractionService._extract_story_strengths(profile, responses)
        ProfileExtractionService._extract_experience_builder(profile, responses)
        ProfileExtractionService._extract_market_targeting(profile, responses)
        ProfileExtractionService._extract_readiness_snapshot(profile, responses)
        
        # Calculate completeness
        profile.profile_completeness = profile.calculate_completeness()
        
        # Update skill count (for quick filtering)
        profile.skill_count = len(profile.technical_skills or [])
        
        await db.commit()
        await db.refresh(profile)
        
        return profile
    
    @staticmethod
    def _extract_foundations(profile: UserProfile, responses: Dict[str, Any]) -> None:
        """Extract from foundations stage"""
        foundations = responses.get("foundations", {})
        
        if not foundations:
            return
        
        # Target role
        profile.target_role = foundations.get("targetRole") or foundations.get("target_role")
        
        # Experience level mapping
        experience_years = foundations.get("yearsOfExperience", 0)
        if isinstance(experience_years, str):
            try:
                experience_years = int(experience_years)
            except (ValueError, TypeError):
                experience_years = 0
        
        profile.years_experience = experience_years
        
        # Map years to experience level
        if experience_years == 0:
            profile.experience_level = ExperienceLevel.ENTRY
        elif experience_years <= 1:
            profile.experience_level = ExperienceLevel.ENTRY
        elif experience_years <= 3:
            profile.experience_level = ExperienceLevel.JUNIOR
        elif experience_years <= 5:
            profile.experience_level = ExperienceLevel.INTERMEDIATE
        elif experience_years <= 8:
            profile.experience_level = ExperienceLevel.SENIOR
        elif experience_years <= 12:
            profile.experience_level = ExperienceLevel.LEAD
        else:
            profile.experience_level = ExperienceLevel.PRINCIPAL
    
    @staticmethod
    def _extract_story_strengths(profile: UserProfile, responses: Dict[str, Any]) -> None:
        """Extract from story_strengths stage"""
        story = responses.get("story_strengths", {})
        
        if not story:
            return
        
        # Key strengths (array)
        strengths = story.get("keyStrengths", [])
        if isinstance(strengths, str):
            # Handle comma-separated string
            strengths = [s.strip() for s in strengths.split(",") if s.strip()]
        profile.key_strengths = strengths if strengths else None
        
        # Career story
        profile.career_story = story.get("careerStory") or story.get("career_story")
        
        # Value proposition
        profile.unique_value_proposition = (
            story.get("uniqueValueProposition") or 
            story.get("value_proposition") or
            story.get("valueProposition")
        )
    
    @staticmethod
    def _extract_experience_builder(profile: UserProfile, responses: Dict[str, Any]) -> None:
        """Extract from experience_builder stage"""
        experience = responses.get("experience_builder", {})
        
        if not experience:
            return
        
        # Technical skills
        skills = experience.get("technicalSkills", [])
        if isinstance(skills, str):
            # Handle comma-separated string
            skills = [s.strip() for s in skills.split(",") if s.strip()]
        
        # Normalize and deduplicate
        if skills:
            # Convert to set to remove duplicates, then back to list
            skills = list(set(s.strip().title() for s in skills if s.strip()))
            profile.technical_skills = skills
        else:
            profile.technical_skills = None
    
    @staticmethod
    def _extract_market_targeting(profile: UserProfile, responses: Dict[str, Any]) -> None:
        """Extract from market_targeting stage"""
        market = responses.get("market_targeting", {})
        
        if not market:
            return
        
        # Target industries
        industries = market.get("targetIndustries", [])
        if isinstance(industries, str):
            industries = [i.strip() for i in industries.split(",") if i.strip()]
        profile.target_industries = industries if industries else None
        
        # Work arrangement
        work_pref = market.get("workArrangement") or market.get("work_arrangement")
        if work_pref:
            # Map string to enum
            work_mapping = {
                "remote": WorkArrangement.REMOTE,
                "hybrid": WorkArrangement.HYBRID,
                "onsite": WorkArrangement.ONSITE,
                "on-site": WorkArrangement.ONSITE,
                "flexible": WorkArrangement.FLEXIBLE,
            }
            profile.work_arrangement = work_mapping.get(work_pref.lower())
        
        # Preferred locations
        locations = market.get("preferredLocations", [])
        if isinstance(locations, str):
            locations = [loc.strip() for loc in locations.split(",") if loc.strip()]
        profile.preferred_locations = locations if locations else None
        
        # Salary expectations
        min_sal = market.get("minSalary") or market.get("min_salary")
        max_sal = market.get("maxSalary") or market.get("max_salary")
        
        if min_sal:
            try:
                profile.min_salary = int(min_sal)
            except (ValueError, TypeError):
                pass
        
        if max_sal:
            try:
                profile.max_salary = int(max_sal)
            except (ValueError, TypeError):
                pass
        
        # Currency
        profile.currency = market.get("currency", "USD")
    
    @staticmethod
    def _extract_readiness_snapshot(profile: UserProfile, responses: Dict[str, Any]) -> None:
        """Extract from readiness_snapshot stage"""
        readiness = responses.get("readiness_snapshot", {})
        
        if not readiness:
            return
        
        # Readiness indicators
        profile.resume_ready = readiness.get("resumeReady", False) or readiness.get("resume_ready", False)
        profile.portfolio_ready = readiness.get("portfolioReady", False) or readiness.get("portfolio_ready", False)
        profile.interview_ready = readiness.get("interviewReady", False) or readiness.get("interview_ready", False)
        
        # Overall readiness score
        readiness_score = readiness.get("readinessScore") or readiness.get("readiness_score")
        if readiness_score:
            try:
                profile.readiness_score = int(readiness_score)
            except (ValueError, TypeError):
                pass
        
        # Extract scanned skills from profile scanner
        scanned_skills = readiness.get("scanned_skills", [])
        if scanned_skills and isinstance(scanned_skills, list):
            # Merge with existing technical_skills (avoid duplicates)
            existing_skills = set(profile.technical_skills or [])
            for skill in scanned_skills:
                if isinstance(skill, str) and skill.strip():
                    existing_skills.add(skill.strip())
            profile.technical_skills = sorted(list(existing_skills))
        
        # Extract scanned projects (store in metadata for now)
        scanned_projects = readiness.get("scanned_projects", [])
        if scanned_projects and isinstance(scanned_projects, list):
            # Store as JSON in profile metadata (if your model supports it)
            # For now, we'll store project names in a field or ignore if no suitable field exists
            pass
    
    @staticmethod
    async def get_profile(user_id: int, db: AsyncSession) -> Optional[UserProfile]:
        """
        Get user profile by user_id.
        
        Args:
            user_id: User ID
            db: Database session
        
        Returns:
            UserProfile or None if not found
        """
        result = await db.execute(
            select(UserProfile).where(UserProfile.user_id == user_id)
        )
        return result.scalar_one_or_none()
    
    @staticmethod
    async def update_from_onboarding(
        user_id: int,
        db: AsyncSession
    ) -> Optional[UserProfile]:
        """
        Update profile from latest onboarding data.
        
        Args:
            user_id: User ID
            db: Database session
        
        Returns:
            Updated UserProfile or None if onboarding not found
        """
        # Get onboarding progress
        result = await db.execute(
            select(OnboardingProgress).where(OnboardingProgress.user_id == user_id)
        )
        onboarding = result.scalar_one_or_none()
        
        if not onboarding:
            return None
        
        return await ProfileExtractionService.extract_from_onboarding(
            onboarding, db
        )
