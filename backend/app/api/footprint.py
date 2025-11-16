from __future__ import annotations

from typing import List, Dict
from urllib.parse import urlparse

from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..api.deps import get_current_user
from ..db.session import get_db
from ..models import User, UserSettings as UserSettingsModel, FootprintScan
from ..schemas.footprint import FootprintScanRequest, FootprintScanResponse
from ..services.footprint_service import scan_targets, scan_targets_enhanced

router = APIRouter(prefix="/footprint", tags=["footprint"])


class ProfileScanRequest(BaseModel):
    """Request to scan professional profiles"""
    links: List[str]


class ProfileScanResponse(BaseModel):
    """Response with extracted profile information"""
    results: List[Dict]


@router.post("/scan", response_model=FootprintScanResponse)
async def scan_footprint(
    payload: FootprintScanRequest,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_db),
) -> FootprintScanResponse:
    flags = scan_targets(payload.targets)
    summary = "Reviewed targets for professionalism flags."

    settings_record = await session.scalar(
        select(UserSettingsModel).where(UserSettingsModel.user_id == current_user.id)
    )
    if settings_record and settings_record.store_footprint_scans:
        stored_any = False
        for flag in flags:
            parsed = urlparse(flag.target if "://" in flag.target else f"https://{flag.target}")
            platform = parsed.netloc.lower() or None
            if platform:
                if "linkedin.com" in platform:
                    platform = "linkedin"
                elif "github.com" in platform:
                    platform = "github"
                elif "twitter.com" in platform or "x.com" in platform:
                    platform = "twitter"
                else:
                    platform = platform
            scan_record = FootprintScan(
                user_id=current_user.id,
                target=flag.target,
                platform=platform,
                severity=flag.severity,
                issues=flag.issues,
                recommendations=flag.recommended_actions,
            )
            session.add(scan_record)
            stored_any = True
        if stored_any:
            await session.commit()

    return FootprintScanResponse(summary=summary, flags=flags)


@router.post("/scan/profiles", response_model=ProfileScanResponse)
async def scan_professional_profiles(
    payload: ProfileScanRequest,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_db),
) -> ProfileScanResponse:
    """
    Enhanced profile scanning that extracts professional information.
    
    Supports:
    - GitHub: Extracts languages, projects, technologies, contributions
    - LinkedIn: Profile structure analysis (limited without API)
    - Portfolio sites: Technologies, project sections
    
    Example:
        POST /api/footprint/scan/profiles
        {
            "links": [
                "https://github.com/username",
                "https://linkedin.com/in/username",
                "https://myportfolio.com"
            ]
        }
    
    Returns detailed information including:
    - Programming languages and proficiency
    - Top projects with descriptions
    - Technologies used
    - Recommendations for improvement
    """
    results = await scan_targets_enhanced(payload.links)
    
    return ProfileScanResponse(results=results)
