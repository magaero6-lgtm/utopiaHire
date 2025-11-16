from __future__ import annotations

import os
import uuid
from pathlib import Path

from fastapi import APIRouter, Depends, File, UploadFile, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from ..api.deps import get_current_user
from ..core.security import hash_password, verify_password
from ..db.session import get_db
from ..models import User
from ..schemas.user import ProfileUpdate, UserRead, PasswordChange

router = APIRouter(prefix="/profile", tags=["profile"])


@router.get("", response_model=UserRead)
async def get_profile(current_user: User = Depends(get_current_user)) -> UserRead:
    return UserRead.from_orm(current_user)


@router.put("", response_model=UserRead)
async def update_profile(
    payload: ProfileUpdate,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_db),
) -> UserRead:
    for field, value in payload.dict(exclude_unset=True).items():
        setattr(current_user, field, value)
    session.add(current_user)
    await session.commit()
    await session.refresh(current_user)
    return UserRead.from_orm(current_user)


@router.post("/avatar", response_model=UserRead)
async def upload_avatar(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_db),
) -> UserRead:
    """Upload user avatar image. Supports JPG, PNG, and WebP formats."""
    
    # Validate file type
    allowed_types = {"image/jpeg", "image/png", "image/webp"}
    if file.content_type not in allowed_types:
        raise HTTPException(
            status_code=400,
            detail="Invalid file format. Supported: JPG, PNG, WebP"
        )
    
    # Validate file size (max 5MB)
    max_size = 5 * 1024 * 1024
    content = await file.read()
    if len(content) > max_size:
        raise HTTPException(
            status_code=400,
            detail="File too large. Maximum size: 5MB"
        )
    
    # Create uploads directory if it doesn't exist
    upload_dir = Path("uploads") / "avatars"
    upload_dir.mkdir(parents=True, exist_ok=True)
    
    # Generate unique filename
    file_ext = file.filename.split(".")[-1] if file.filename else "jpg"
    filename = f"{current_user.id}_{uuid.uuid4().hex}.{file_ext}"
    filepath = upload_dir / filename
    
    # Save file
    with open(filepath, "wb") as f:
        f.write(content)
    
    # Delete old avatar if exists
    if current_user.profile_picture_url:
        try:
            old_path = Path(current_user.profile_picture_url)
            if old_path.exists():
                old_path.unlink()
        except Exception:
            pass  # Silently fail if old file can't be deleted
    
    # Update user profile_picture_url
    avatar_url = f"uploads/avatars/{filename}"
    current_user.profile_picture_url = avatar_url
    
    session.add(current_user)
    await session.commit()
    await session.refresh(current_user)
    
    return UserRead.from_orm(current_user)


@router.post("/change-password", response_model=dict)
async def change_password(
    payload: PasswordChange,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_db),
) -> dict:
    """Change user password. Requires current password verification."""
    
    # Verify current password
    if not verify_password(payload.current_password, current_user.hashed_password):
        raise HTTPException(
            status_code=400,
            detail="Current password is incorrect"
        )
    
    # Update password
    current_user.hashed_password = hash_password(payload.new_password)
    session.add(current_user)
    await session.commit()
    
    return {"message": "Password changed successfully"}
