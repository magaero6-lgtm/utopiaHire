from __future__ import annotations

import asyncio
import json
from typing import Optional

import httpx
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..api.deps import get_current_user
from ..core.config import get_settings
from ..db.session import get_db
from ..models import (
    JobMatchHistory,
    OnboardingProgress,
    SavedJob,
    User,
    UserSettings as UserSettingsModel,
)
from ..schemas.jobs import JobMatchRequest, JobMatchResponse, JobPreferenceProfile
from ..schemas.response import PaginatedResponse
from ..services.job_feed import fetch_remoteok_jobs, write_jobs_to_file
from ..services.job_service import get_top_matches, reload_job_cache

router = APIRouter(prefix="/jobs", tags=["jobs"])
settings = get_settings()


def _merge_values(target: set[str], values: Optional[object]) -> None:
    if not values:
        return
    if isinstance(values, str):
        values = [values]
    elif not isinstance(values, (list, tuple, set)):
        return
    for value in values:
        if not value:
            continue
        cleaned = value.strip()
        if not cleaned:
            continue
        target.add(cleaned)


async def _build_user_preference_profile(
    session: AsyncSession,
    user: User,
    overrides: Optional[JobPreferenceProfile],
) -> Optional[JobPreferenceProfile]:
    buckets: dict[str, set[str]] = {
        "preferred_titles": set(),
        "preferred_locations": set(),
        "preferred_companies": set(),
        "excluded_titles": set(),
        "excluded_companies": set(),
        "must_have_skills": set(),
        "focus_tags": set(),
        "work_modes": set(),
    }

    if overrides:
        override_data = overrides.model_dump(exclude_none=True)
        for key, values in override_data.items():
            if key in buckets:
                _merge_values(buckets[key], values)

    progress = await session.scalar(
        select(OnboardingProgress).where(OnboardingProgress.user_id == user.id)
    )
    if progress and progress.responses:
        responses = progress.responses or {}
        targeting: dict[str, object] = {}
        for candidate in (
            responses.get("market_targeting"),
            responses.get("MARKET_TARGETING"),
        ):
            if isinstance(candidate, dict):
                targeting = candidate
                break

        _merge_values(
            buckets["preferred_titles"],
            targeting.get("preferred_titles")
            or targeting.get("target_roles")
            or targeting.get("roles"),
        )
        _merge_values(
            buckets["preferred_locations"],
            targeting.get("preferred_locations")
            or targeting.get("locations")
            or targeting.get("markets"),
        )
        _merge_values(
            buckets["preferred_companies"],
            targeting.get("preferred_companies")
            or targeting.get("companies"),
        )
        _merge_values(
            buckets["excluded_titles"],
            targeting.get("excluded_titles") or targeting.get("blocked_titles"),
        )
        _merge_values(
            buckets["excluded_companies"],
            targeting.get("excluded_companies")
            or targeting.get("blocked_companies"),
        )
        _merge_values(
            buckets["must_have_skills"],
            targeting.get("must_have_skills")
            or targeting.get("non_negotiable_skills")
            or targeting.get("skills"),
        )
        _merge_values(
            buckets["focus_tags"],
            targeting.get("focus_tags")
            or targeting.get("industries")
            or targeting.get("domains"),
        )
        _merge_values(
            buckets["work_modes"],
            targeting.get("work_modes")
            or targeting.get("work_preferences")
            or targeting.get("work_style"),
        )

    saved_jobs_result = await session.execute(
        select(SavedJob).where(SavedJob.user_id == user.id)
    )
    for saved_job in saved_jobs_result.scalars():
        _merge_values(buckets["preferred_titles"], [saved_job.title])
        _merge_values(buckets["preferred_companies"], [saved_job.company])
        _merge_values(
            buckets["preferred_locations"],
            [saved_job.location] if saved_job.location else None,
        )
        if saved_job.meta:
            try:
                meta = json.loads(saved_job.meta)
            except json.JSONDecodeError:
                meta = None
            if isinstance(meta, dict):
                _merge_values(buckets["focus_tags"], meta.get("tags") or meta.get("skills"))
            elif isinstance(meta, list):
                _merge_values(buckets["focus_tags"], meta)

    if not any(buckets.values()):
        return overrides

    def _finalize(key: str) -> Optional[list[str]]:
        if not buckets[key]:
            return None
        return sorted(buckets[key], key=str.lower)

    return JobPreferenceProfile(
        preferred_titles=_finalize("preferred_titles"),
        preferred_locations=_finalize("preferred_locations"),
        preferred_companies=_finalize("preferred_companies"),
        excluded_titles=_finalize("excluded_titles"),
        excluded_companies=_finalize("excluded_companies"),
        must_have_skills=_finalize("must_have_skills"),
        focus_tags=_finalize("focus_tags"),
        work_modes=_finalize("work_modes"),
    )


@router.post("/match", response_model=list[JobMatchResponse])
async def match_jobs(
    payload: JobMatchRequest,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_db),
) -> list[JobMatchResponse]:
    user_skills = payload.skills
    region = payload.region or current_user.region.value
    preference_profile = await _build_user_preference_profile(session, current_user, payload.preferences)
    matches = get_top_matches(user_skills, region, preferences=preference_profile)

    settings_record = await session.scalar(
        select(UserSettingsModel).where(UserSettingsModel.user_id == current_user.id)
    )
    if settings_record and settings_record.store_job_matches and matches:
        snapshot = [match.model_dump(mode="python") for match in matches[:5]]
        history = JobMatchHistory(
            user_id=current_user.id,
            skills=user_skills,
            region=region,
            results=snapshot,
        )
        session.add(history)
        await session.commit()

    return matches


@router.get("/match/paginated", response_model=PaginatedResponse)
async def match_jobs_paginated(
    skills: str = Query(..., description="Comma-separated list of skills"),
    region: Optional[str] = Query(None, description="Optional region"),
    page: int = Query(1, ge=1, description="Page number (1-indexed)"),
    page_size: int = Query(10, ge=1, le=100, description="Items per page"),
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_db),
) -> PaginatedResponse:
    """Get paginated job matches with pagination metadata."""
    user_skills = [s.strip() for s in skills.split(",") if s.strip()]
    region = region or (current_user.region.value if current_user else None)
    preference_profile = await _build_user_preference_profile(session, current_user, None)

    all_matches = get_top_matches(user_skills, region, preferences=preference_profile)

    total = len(all_matches)
    total_pages = (total + page_size - 1) // page_size

    if page > total_pages and total > 0:
        page = total_pages

    start_idx = (page - 1) * page_size
    end_idx = start_idx + page_size
    page_data = all_matches[start_idx:end_idx]

    return PaginatedResponse(
        success=True,
        data=page_data,
        pagination={
            "total": total,
            "page": page,
            "page_size": page_size,
            "total_pages": total_pages,
        },
        message="Job matches retrieved successfully",
    )


@router.post("/admin/refresh-feed", response_model=dict)
async def refresh_job_feed(current_user: User = Depends(get_current_user)) -> dict:
    """Trigger a background refresh of the curated job listings."""

    allowed = {email.lower() for email in settings.job_feed_admin_emails}
    if allowed and current_user.email.lower() not in allowed:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to refresh job feed")

    try:
        jobs = await fetch_remoteok_jobs(
            limit=settings.job_feed_limit,
            region_keywords=settings.job_feed_regions,
            timeout=15.0,
        )
    except httpx.HTTPError as exc:
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail=f"Upstream feed error: {exc}") from exc

    if not jobs:
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail="No jobs fetched from upstream")

    await asyncio.to_thread(write_jobs_to_file, jobs)
    reload_job_cache()

    return {"message": "Job feed refreshed", "saved": len(jobs)}


# ============================================================================
# NEW: Real Job Board Integration
# ============================================================================

@router.get("/feed", response_model=list[dict])
async def get_job_feed(
    limit: int = Query(20, ge=1, le=50),
    use_cache: bool = Query(True),
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_db),
) -> list[dict]:
    """
    Get real job listings from RemoteOK and Remotive APIs.
    
    **NEW**: Replaces sample_jobs.json with live job data.
    
    Features:
    - Fetches real jobs from multiple sources
    - Personalized match scoring based on your profile
    - Cached for performance (refreshed hourly)
    - Jobs sorted by match score (best matches first)
    
    Args:
        limit: Maximum number of jobs (1-50)
        use_cache: Use cached results if available (default: True)
    
    Returns:
        List of job listings with match scores
    """
    from ..services.job_service import get_real_jobs
    
    jobs = await get_real_jobs(
        user_id=current_user.id,
        db=session,
        limit=limit,
        use_cache=use_cache
    )
    
    return jobs


@router.post("/admin/refresh-real-jobs", response_model=dict)
async def refresh_real_job_cache(
    current_user: User = Depends(get_current_user)
) -> dict:
    """
    Manually refresh the real job cache (admin only).
    
    Forces a fresh fetch from all job board APIs.
    """
    allowed = {email.lower() for email in settings.job_feed_admin_emails}
    if allowed and current_user.email.lower() not in allowed:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to refresh job cache"
        )
    
    from ..services.job_service import refresh_job_cache
    
    count = await refresh_job_cache()
    
    return {
        "message": "Real job cache refreshed",
        "jobs_fetched": count
    }
