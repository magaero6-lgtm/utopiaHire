from __future__ import annotations

from datetime import datetime
from typing import Any, Dict

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..api.deps import get_current_user
from ..db.session import get_db
from ..models import (
    User,
    OnboardingProgress,
    UserProfile,
    UserSettings,
    ResumeHistory,
)

router = APIRouter(prefix="/user", tags=["user"])


@router.get("/export-data")
async def export_user_data(
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_db),
) -> Dict[str, Any]:
    """
    Export all user data for download (GDPR compliance).
    Returns a comprehensive JSON object with all user information.
    """
    
    # User basic info
    full_name = None
    if current_user.first_name or current_user.last_name:
        parts = [p for p in [current_user.first_name, current_user.last_name] if p]
        full_name = " ".join(parts)
    
    user_data = {
        "user_id": current_user.id,
        "email": current_user.email,
        "first_name": current_user.first_name,
        "last_name": current_user.last_name,
        "full_name": full_name,
        "region": current_user.region.value if current_user.region else None,
        "gender": current_user.gender.value if current_user.gender else None,
        "phone": current_user.phone,
        "location": current_user.location,
        "bio": current_user.bio,
        "linkedin": current_user.linkedin,
        "github": current_user.github,
        "portfolio": current_user.portfolio,
        "profile_picture_url": current_user.profile_picture_url,
        "created_at": current_user.created_at.isoformat() if current_user.created_at else None,
        "is_active": current_user.is_active,
    }
    
    # Onboarding progress
    onboarding = await session.scalar(
        select(OnboardingProgress).where(OnboardingProgress.user_id == current_user.id)
    )
    if onboarding:
        user_data["onboarding"] = {
            "is_complete": onboarding.is_complete,
            "current_stage": onboarding.current_stage.value if onboarding.current_stage else None,
            "last_completed_stage": onboarding.last_completed_stage.value if onboarding.last_completed_stage else None,
            "completed_stages": onboarding.completed_stages,
            "responses": onboarding.responses,
            "created_at": onboarding.created_at.isoformat() if onboarding.created_at else None,
            "completed_at": onboarding.completed_at.isoformat() if onboarding.completed_at else None,
        }
    
    # User profile
    profile = await session.scalar(
        select(UserProfile).where(UserProfile.user_id == current_user.id)
    )
    if profile:
        user_data["profile"] = {
            "target_role": profile.target_role,
            "experience_level": profile.experience_level.value if profile.experience_level else None,
            "years_experience": profile.years_experience,
            "current_company": profile.current_company,
            "location": profile.location,
            "work_arrangement": profile.work_arrangement.value if profile.work_arrangement else None,
            "key_skills": profile.key_skills,
            "industries": profile.industries,
            "education_level": profile.education_level,
            "certifications": profile.certifications,
            "career_goals": profile.career_goals,
            "preferred_company_sizes": profile.preferred_company_sizes,
            "salary_expectation": profile.salary_expectation,
            "profile_completeness": profile.profile_completeness,
            "created_at": profile.created_at.isoformat() if profile.created_at else None,
            "updated_at": profile.updated_at.isoformat() if profile.updated_at else None,
        }
    
    # User settings
    settings = await session.scalar(
        select(UserSettings).where(UserSettings.user_id == current_user.id)
    )
    if settings:
        user_data["settings"] = {
            "email_notifications": settings.email_notifications,
            "interview_reminders": settings.interview_reminders,
            "job_recommendations": settings.job_recommendations,
            "daily_digest": settings.daily_digest,
            "theme": settings.theme,
            "store_resume_history": settings.store_resume_history,
            "store_interview_history": settings.store_interview_history,
            "store_job_matches": settings.store_job_matches,
            "store_portfolio_projects": settings.store_portfolio_projects,
            "store_footprint_scans": settings.store_footprint_scans,
            "created_at": settings.created_at.isoformat() if settings.created_at else None,
            "updated_at": settings.updated_at.isoformat() if settings.updated_at else None,
        }
    
    # Resume history
    resumes = await session.scalars(
        select(ResumeHistory)
        .where(ResumeHistory.user_id == current_user.id)
        .order_by(ResumeHistory.created_at.desc())
    )
    resume_list = []
    for resume in resumes:
        resume_list.append({
            "id": resume.id,
            "filename": resume.filename,
            "file_size": resume.file_size,
            "created_at": resume.created_at.isoformat() if resume.created_at else None,
        })
    user_data["resumes"] = resume_list
    
    # Export metadata
    user_data["export_metadata"] = {
        "exported_at": datetime.utcnow().isoformat(),
        "format_version": "1.0",
        "note": "This is a complete export of your UtopiaHire account data.",
    }
    
    return user_data


@router.delete("/account")
async def delete_account(
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_db),
) -> Dict[str, str]:
    """
    Delete user account and all associated data (GDPR right to erasure).
    WARNING: This action is irreversible.
    """
    
    # Delete user (cascade will handle related records)
    await session.delete(current_user)
    await session.commit()
    
    return {
        "message": "Account successfully deleted",
        "deleted_at": datetime.utcnow().isoformat(),
    }
