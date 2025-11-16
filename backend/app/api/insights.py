from __future__ import annotations

from typing import List

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..api.deps import get_current_user
from ..db.session import get_db
from ..models import ResumeHistory, User
from ..schemas.insights import CareerInsightsResponse
from ..services.insights_service import build_insights
from ..services.activity_service import build_recent_activity

router = APIRouter(prefix="/insights", tags=["insights"])


@router.get("/career", response_model=CareerInsightsResponse)
async def get_career_insights(
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_db),
) -> CareerInsightsResponse:
    # Get resume scores
    resume_result = await session.execute(
        select(ResumeHistory.score).where(ResumeHistory.user_id == current_user.id).order_by(ResumeHistory.created_at.desc())
    )
    resume_scores: List[float] = [row[0] for row in resume_result.all()]

    # Get interview scores from actual completed sessions
    from ..models import InterviewSessionRecord
    interview_result = await session.execute(
        select(InterviewSessionRecord.overall_score)
        .where(
            InterviewSessionRecord.user_id == current_user.id,
            InterviewSessionRecord.completed_at.isnot(None),
            InterviewSessionRecord.overall_score.isnot(None)
        )
        .order_by(InterviewSessionRecord.completed_at.desc())
    )
    interview_scores: List[float] = [row[0] for row in interview_result.all()]

    # Get saved jobs count as market alignment proxy
    from ..models import SavedJob
    saved_jobs_result = await session.execute(
        select(SavedJob).where(SavedJob.user_id == current_user.id)
    )
    saved_jobs_count = len(saved_jobs_result.all())

    # Get user's onboarding progress for personalization
    from ..models import OnboardingProgress
    onboarding_result = await session.execute(
        select(OnboardingProgress).where(OnboardingProgress.user_id == current_user.id)
    )
    onboarding = onboarding_result.scalar_one_or_none()

    # Build recent activity from actual user events
    recent_activity = await build_recent_activity(current_user, session)

    return build_insights(
        user=current_user,
        resume_scores=resume_scores,
        interview_scores=interview_scores,
        saved_jobs_count=saved_jobs_count,
        onboarding=onboarding,
        recent_activity=recent_activity,
    )
