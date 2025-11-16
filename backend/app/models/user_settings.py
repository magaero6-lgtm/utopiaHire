from __future__ import annotations

from datetime import datetime

from typing import TYPE_CHECKING

from enum import Enum

from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ..db.base_class import Base


if TYPE_CHECKING:  # pragma: no cover - type checking only
    from .user import User


class UserSettings(Base):
    __tablename__ = "user_settings"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False, index=True
    )
    email_notifications: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    interview_reminders: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    job_recommendations: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    daily_digest: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    theme: Mapped[str] = mapped_column(String(20), default="auto", nullable=False)
    store_resume_history: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    store_interview_history: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    store_job_matches: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    store_portfolio_projects: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    store_footprint_scans: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False
    )

    user: Mapped["User"] = relationship("User", back_populates="settings", lazy="joined")

    def apply_updates(self, **kwargs) -> None:
        for key, value in kwargs.items():
            if value is None:
                continue
            if hasattr(self, key):
                if isinstance(value, Enum):
                    value = value.value
                setattr(self, key, value)
