from __future__ import annotations

from typing import List

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from .deps import get_current_user
from ..db.session import get_db
from ..models import User
from ..schemas.onboarding import (
    OnboardingProgressRead,
    StageDefinition,
    StageSubmission,
    StageSubmissionResponse,
)
from ..schemas.user import UserRead
from ..services.onboarding_service import (
    build_progress_response,
    fetch_progress,
    stage_definitions,
    submit_stage,
)

router = APIRouter(prefix="/onboarding", tags=["onboarding"])


@router.get("/stages", response_model=List[StageDefinition])
async def list_stage_definitions() -> List[StageDefinition]:
    return stage_definitions()


@router.get("/progress", response_model=OnboardingProgressRead)
async def get_progress(
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_db),
) -> OnboardingProgressRead:
    progress = await fetch_progress(session, current_user)
    await session.commit()
    return build_progress_response(progress)


@router.put("/stage", response_model=StageSubmissionResponse)
async def submit_onboarding_stage(
    payload: StageSubmission,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_db),
) -> StageSubmissionResponse:
    progress = await submit_stage(session, current_user, payload)
    await session.commit()
    await session.refresh(current_user)
    return StageSubmissionResponse(
        progress=build_progress_response(progress),
        user=UserRead.from_orm(current_user),
    )
