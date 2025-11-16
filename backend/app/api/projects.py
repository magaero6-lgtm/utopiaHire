from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..api.deps import get_current_user
from ..models import User, OnboardingProgress
from ..schemas.projects import (
    ProjectHelpRequest,
    ProjectHelpResponse,
    ProjectSuggestion,
    ProjectSuggestionRequest,
    ProjectSuggestionResponse,
)
from ..services.project_service import generate_project_help, suggest_projects
from ..db.session import get_db
from ..models import UserSettings as UserSettingsModel, PortfolioProjectPlan

router = APIRouter(prefix="/projects", tags=["projects"])


@router.post("/suggest", response_model=ProjectSuggestionResponse)
async def suggest_projects_endpoint(
    payload: ProjectSuggestionRequest,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_db),
) -> ProjectSuggestionResponse:
    """
    Suggest portfolio projects personalized to user's occupation and experience.
    
    Uses onboarding data (target role, experience level, skills) from FairLaunch Pathway
    to generate highly relevant project suggestions.
    """
    # Fetch user's onboarding progress (for potential future use)
    onboarding_result = await session.execute(
        select(OnboardingProgress).where(OnboardingProgress.user_id == current_user.id)
    )
    onboarding = onboarding_result.scalar_one_or_none()
    
    result = await suggest_projects(
        mode=payload.mode,
        skills=payload.primary_skills,
        roles=payload.target_roles,
        industry=payload.industry_focus,
        user_id=current_user.id,
        db=session,
        region=current_user.region.value if current_user.region else None,
    )
    suggestions = [ProjectSuggestion(**item) for item in result["projects"]]
    return ProjectSuggestionResponse(
        mode=result["mode"],
        coaching=result["coaching"],
        suggestions=suggestions,
    )


@router.post("/help", response_model=ProjectHelpResponse)
async def project_help_endpoint(
    payload: ProjectHelpRequest,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_db),
) -> ProjectHelpResponse:
    support = await generate_project_help(
        mode=payload.mode,
        title=payload.title,
        description=payload.description,
        tech_stack=payload.tech_stack,
        outcome=payload.outcome,
        difficulty=payload.difficulty,
    )
    response = ProjectHelpResponse(**support)

    settings_record = await session.scalar(
        select(UserSettingsModel).where(UserSettingsModel.user_id == current_user.id)
    )
    if settings_record and settings_record.store_portfolio_projects:
        plan = PortfolioProjectPlan(
            user_id=current_user.id,
            mode=payload.mode,
            title=response.title,
            description=payload.description,
            tech_stack=list(payload.tech_stack or []),
            difficulty=payload.difficulty,
            outcome=payload.outcome,
            steps=response.steps,
            tips=response.tips,
        )
        session.add(plan)
        await session.commit()

    return response
