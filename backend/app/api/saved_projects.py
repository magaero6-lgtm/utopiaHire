from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status, Response
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..api.deps import get_current_user
from ..db.session import get_db
from ..models import PortfolioProjectPlan, User
from ..schemas.projects import SavedProjectCreate, SavedProjectRead

router = APIRouter(prefix="/saved-projects", tags=["saved_projects"])


@router.get("", response_model=list[SavedProjectRead])
async def list_saved_projects(
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_db),
) -> list[SavedProjectRead]:
    """Get all saved project plans for the current user"""
    result = await session.execute(
        select(PortfolioProjectPlan).where(PortfolioProjectPlan.user_id == current_user.id)
    )
    projects = result.scalars().all()
    return [SavedProjectRead.from_orm(proj) for proj in projects]


@router.post("", response_model=SavedProjectRead, status_code=status.HTTP_201_CREATED)
async def create_saved_project(
    payload: SavedProjectCreate,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_db),
) -> SavedProjectRead:
    """Save a project suggestion for later reference"""
    project = PortfolioProjectPlan(
        user_id=current_user.id,
        mode=payload.mode,
        title=payload.title,
        description=payload.description,
        tech_stack=payload.tech_stack or [],
        difficulty=payload.difficulty,
        outcome=payload.outcome,
        steps=payload.steps or [],
        tips=payload.tips or [],
    )
    session.add(project)
    await session.commit()
    await session.refresh(project)
    return SavedProjectRead.from_orm(project)


@router.delete("/{project_id}", status_code=status.HTTP_204_NO_CONTENT, response_class=Response)
async def delete_saved_project(
    project_id: int,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_db),
) -> Response:
    """Delete a saved project plan"""
    result = await session.execute(
        select(PortfolioProjectPlan).where(
            PortfolioProjectPlan.id == project_id,
            PortfolioProjectPlan.user_id == current_user.id
        )
    )
    saved_project = result.scalar_one_or_none()
    if not saved_project:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Saved project not found")
    await session.delete(saved_project)
    await session.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
