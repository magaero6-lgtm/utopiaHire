from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status, Response
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..api.deps import get_current_user
from ..db.session import get_db
from ..models import SavedJob, User
from ..schemas.saved_job import SavedJobCreate, SavedJobRead

router = APIRouter(prefix="/saved-jobs", tags=["saved_jobs"])


@router.get("", response_model=list[SavedJobRead])
async def list_saved_jobs(
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_db),
) -> list[SavedJobRead]:
    result = await session.execute(select(SavedJob).where(SavedJob.user_id == current_user.id))
    jobs = result.scalars().all()
    return [SavedJobRead.from_orm(job) for job in jobs]


@router.post("", response_model=SavedJobRead, status_code=status.HTTP_201_CREATED)
async def create_saved_job(
    payload: SavedJobCreate,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_db),
) -> SavedJobRead:
    # Use by_alias=True so incoming 'metadata' maps to model attribute 'meta'
    job = SavedJob(user_id=current_user.id, **payload.dict(by_alias=True))
    session.add(job)
    await session.commit()
    await session.refresh(job)
    return SavedJobRead.from_orm(job)


@router.delete("/{job_id}", status_code=status.HTTP_204_NO_CONTENT, response_class=Response)
async def delete_saved_job(
    job_id: int,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_db),
) -> Response:
    result = await session.execute(
        select(SavedJob).where(SavedJob.id == job_id, SavedJob.user_id == current_user.id)
    )
    saved_job = result.scalar_one_or_none()
    if not saved_job:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Saved job not found")
    await session.delete(saved_job)
    await session.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
