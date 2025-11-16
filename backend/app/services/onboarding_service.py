from __future__ import annotations

from datetime import datetime
from typing import Dict, List, Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..models import OnboardingProgress, OnboardingStage, User
from ..schemas.onboarding import (
    OnboardingProgressRead,
    StageDefinition,
    StageSubmission,
)

STAGE_SEQUENCE: List[OnboardingStage] = OnboardingStage.ordered()

STAGE_DEFINITIONS: Dict[OnboardingStage, StageDefinition] = {
    OnboardingStage.FOUNDATIONS: StageDefinition(
        key=OnboardingStage.FOUNDATIONS,
        title="Foundations",
        headline="Lay the groundwork for a fair job search",
        description="Capture identity basics, consent preferences, and accessibility needs.",
    ),
    OnboardingStage.STORY_STRENGTHS: StageDefinition(
        key=OnboardingStage.STORY_STRENGTHS,
        title="Story & Strengths",
        headline="Tell us where you want to go",
        description="Gather ambitions, role interests, working style, and self-rated strengths.",
    ),
    OnboardingStage.EXPERIENCE_BUILDER: StageDefinition(
        key=OnboardingStage.EXPERIENCE_BUILDER,
        title="Experience Builder",
        headline="Map the experiences that shaped you",
        description="Upload a résumé or walk through a guided wizard for history, wins, and education.",
    ),
    OnboardingStage.MARKET_TARGETING: StageDefinition(
        key=OnboardingStage.MARKET_TARGETING,
        title="Market Targeting",
        headline="Zero in on the roles that fit",
        description="Select titles, salary bands, company sizes, and cultural factors you care about.",
    ),
    OnboardingStage.READINESS_SNAPSHOT: StageDefinition(
        key=OnboardingStage.READINESS_SNAPSHOT,
        title="Readiness Snapshot",
        headline="Gauge the confidence to tell your story",
        description="Capture interview comfort signals, proud moments, and supporting links.",
    ),
    OnboardingStage.CONSENT_LAUNCH: StageDefinition(
        key=OnboardingStage.CONSENT_LAUNCH,
        title="Consent & Launch",
        headline="Review, consent, and launch your fair search",
        description="Confirm what we captured and generate your personalized action plan.",
    ),
}


def _stage_after(stage: OnboardingStage) -> Optional[OnboardingStage]:
    try:
        index = STAGE_SEQUENCE.index(stage)
    except ValueError:  # pragma: no cover - defensive guard
        return None
    if index + 1 < len(STAGE_SEQUENCE):
        return STAGE_SEQUENCE[index + 1]
    return None


def stage_definitions() -> List[StageDefinition]:
    return [STAGE_DEFINITIONS[stage] for stage in STAGE_SEQUENCE]


async def ensure_progress(session: AsyncSession, user: User) -> OnboardingProgress:
    result = await session.execute(
        select(OnboardingProgress).where(OnboardingProgress.user_id == user.id)
    )
    progress = result.scalar_one_or_none()
    if progress:
        return progress

    progress = OnboardingProgress(
        user_id=user.id,
        current_stage=STAGE_SEQUENCE[0],
        completed_stages=[],
        responses={},
        last_completed_stage=None,
    )
    session.add(progress)
    user.onboarding_stage = STAGE_SEQUENCE[0]
    user.onboarding_completed = False
    return progress


async def fetch_progress(session: AsyncSession, user: User) -> OnboardingProgress:
    progress = await ensure_progress(session, user)
    await session.flush()
    return progress


def _progress_to_schema(progress: OnboardingProgress) -> OnboardingProgressRead:
    if progress.is_complete:
        next_stage: Optional[OnboardingStage] = None
    elif progress.last_completed_stage is None:
        next_stage = progress.current_stage
    else:
        next_stage = _stage_after(progress.last_completed_stage)
        if next_stage is None:
            next_stage = progress.current_stage
    return OnboardingProgressRead(
        current_stage=progress.current_stage,
        last_completed_stage=progress.last_completed_stage,
        completed_stages=progress.completed_stages,
        responses=progress.responses,
        is_complete=progress.is_complete,
        completed_at=progress.completed_at,
        stage_sequence=STAGE_SEQUENCE,
        next_stage=next_stage,
    )


async def submit_stage(
    session: AsyncSession,
    user: User,
    payload: StageSubmission,
) -> OnboardingProgress:
    progress = await ensure_progress(session, user)
    progress.mark_stage_complete(payload.stage, payload.data)

    if payload.completed:
        next_stage = _stage_after(payload.stage)
        if next_stage:
            progress.set_current_stage(next_stage)
            user.onboarding_stage = next_stage
            user.onboarding_completed = False
            user.onboarding_completed_at = None
        else:
            progress.set_current_stage(payload.stage)
            progress.mark_complete()
            user.onboarding_stage = None
            user.onboarding_completed = True
            user.onboarding_completed_at = datetime.utcnow()
            
            # Extract UserProfile from completed onboarding
            from .profile_extraction_service import ProfileExtractionService
            await ProfileExtractionService.extract_from_onboarding(progress, session)
    else:
        progress.set_current_stage(payload.stage)
        user.onboarding_stage = payload.stage
        user.onboarding_completed = False
        user.onboarding_completed_at = None

    await session.flush()
    return progress


def build_progress_response(progress: OnboardingProgress) -> OnboardingProgressRead:
    return _progress_to_schema(progress)
