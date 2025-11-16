from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING, Dict, List, Optional

from sqlalchemy import DateTime, ForeignKey, Integer, JSON, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ..db.base_class import Base

if TYPE_CHECKING:  # pragma: no cover - type checking only
    from .user import User


class FootprintScan(Base):
    __tablename__ = "footprint_scans"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    target: Mapped[str] = mapped_column(Text, nullable=False)
    platform: Mapped[Optional[str]] = mapped_column(String(120), nullable=True)
    severity: Mapped[str] = mapped_column(String(32), nullable=False)
    issues: Mapped[List[str]] = mapped_column(JSON, nullable=False)
    recommendations: Mapped[List[str]] = mapped_column(JSON, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False, index=True)

    user: Mapped["User"] = relationship("User", back_populates="footprint_scans", lazy="joined")


class PortfolioProjectPlan(Base):
    __tablename__ = "portfolio_project_plans"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    mode: Mapped[str] = mapped_column(String(32), nullable=False)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=True)
    tech_stack: Mapped[List[str]] = mapped_column(JSON, nullable=False, default=list)
    difficulty: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)
    outcome: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    steps: Mapped[List[str]] = mapped_column(JSON, nullable=False)
    tips: Mapped[List[str]] = mapped_column(JSON, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False, index=True)

    user: Mapped["User"] = relationship("User", back_populates="portfolio_project_plans", lazy="joined")


class JobMatchHistory(Base):
    __tablename__ = "job_match_history"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    skills: Mapped[List[str]] = mapped_column(JSON, nullable=False)
    region: Mapped[str] = mapped_column(String(120), nullable=False)
    results: Mapped[List[Dict[str, object]]] = mapped_column(JSON, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False, index=True)

    user: Mapped["User"] = relationship("User", back_populates="job_match_history", lazy="joined")
