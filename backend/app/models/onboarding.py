from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import TYPE_CHECKING, Any, Dict, List, Optional

from sqlalchemy import Boolean, DateTime, Enum as SQLEnum, ForeignKey, Integer, JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ..db.base_class import Base

if TYPE_CHECKING:
    from .user import User


class OnboardingStage(str, Enum):
    FOUNDATIONS = "foundations"
    STORY_STRENGTHS = "story_strengths"
    EXPERIENCE_BUILDER = "experience_builder"
    MARKET_TARGETING = "market_targeting"
    READINESS_SNAPSHOT = "readiness_snapshot"
    CONSENT_LAUNCH = "consent_launch"

    @classmethod
    def ordered(cls) -> List["OnboardingStage"]:
        return [
            cls.FOUNDATIONS,
            cls.STORY_STRENGTHS,
            cls.EXPERIENCE_BUILDER,
            cls.MARKET_TARGETING,
            cls.READINESS_SNAPSHOT,
            cls.CONSENT_LAUNCH,
        ]


class OnboardingProgress(Base):
    __tablename__ = "onboarding_progress"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False, index=True
    )
    current_stage: Mapped[OnboardingStage] = mapped_column(
        SQLEnum(
            OnboardingStage,
            name="onboarding_stage_enum",
            values_callable=lambda enum_cls: [member.value for member in enum_cls],
            validate_strings=True,
        ),
        nullable=False,
    )
    last_completed_stage: Mapped[Optional[OnboardingStage]] = mapped_column(
        SQLEnum(
            OnboardingStage,
            name="onboarding_stage_enum",
            values_callable=lambda enum_cls: [member.value for member in enum_cls],
            validate_strings=True,
        ),
        nullable=True,
    )
    completed_stages: Mapped[List[str]] = mapped_column(JSON, default=list, nullable=False)
    responses: Mapped[Dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)
    is_complete: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    completed_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False
    )

    user: Mapped["User"] = relationship("User", back_populates="onboarding_progress", lazy="joined")

    def mark_stage_complete(self, stage: OnboardingStage, data: Dict[str, Any]) -> None:
        responses = dict(self.responses or {})
        responses[stage.value] = data
        self.responses = responses

        completed = list(self.completed_stages or [])
        if stage.value not in completed:
            completed.append(stage.value)
        self.completed_stages = completed
        self.last_completed_stage = stage

    def set_current_stage(self, stage: OnboardingStage) -> None:
        self.current_stage = stage

    def mark_complete(self) -> None:
        self.is_complete = True
        self.completed_at = datetime.utcnow()

    @property
    def completed_stage_set(self) -> set[str]:
        return set(self.completed_stages or [])
