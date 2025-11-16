from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..api.deps import get_current_user
from ..db.session import get_db
from ..models import User, UserSettings as UserSettingsModel
from ..schemas.user import UserSettings, UserSettingsUpdate

router = APIRouter(prefix="/settings", tags=["settings"])


@router.get("", response_model=UserSettings)
async def get_settings(
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_db),
) -> UserSettings:
    """Get user settings and preferences."""
    record = await session.scalar(
        select(UserSettingsModel).where(UserSettingsModel.user_id == current_user.id)
    )

    if not record:
        record = UserSettingsModel(user_id=current_user.id)
        session.add(record)
        await session.commit()
        await session.refresh(record)

    return UserSettings.model_validate(record, from_attributes=True)


@router.put("", response_model=UserSettings)
async def update_settings(
    payload: UserSettingsUpdate,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_db),
) -> UserSettings:
    """Update user settings and preferences."""
    record = await session.scalar(
        select(UserSettingsModel).where(UserSettingsModel.user_id == current_user.id)
    )

    if not record:
        record = UserSettingsModel(user_id=current_user.id)
        session.add(record)

    updates = payload.model_dump(exclude_unset=True)
    if not updates:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="No settings provided")

    record.apply_updates(**updates)
    await session.commit()
    await session.refresh(record)
    return UserSettings.model_validate(record, from_attributes=True)


@router.get("/health", response_model=dict)
async def get_health() -> dict:
    """Health check for settings endpoint."""
    return {"status": "healthy"}
