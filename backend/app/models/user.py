from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import TYPE_CHECKING, List, Optional

from sqlalchemy import Boolean, Column, DateTime, Enum as SQLEnum, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ..db.base_class import Base
from .onboarding import OnboardingStage

if TYPE_CHECKING:
    from .analytics import Analytics
    from .interview import InterviewSessionRecord
    from .resume import ResumeHistory
    from .saved_job import SavedJob
    from .session import UserSession
    from .user_settings import UserSettings
    from .data_retention import FootprintScan, JobMatchHistory, PortfolioProjectPlan
    from .onboarding import OnboardingProgress
    from .user_profile import UserProfile
    from .resume_feedback import ResumeFeedback


class RegionEnum(str, Enum):
    africa = "Africa"
    mena = "MENA"
    europe = "Europe"
    asia = "Asia"
    north_america = "North America"
    south_america = "South America"
    oceania = "Oceania"


class GenderEnum(str, Enum):
    male = "Male"
    female = "Female"
    non_binary = "Non-binary"
    prefer_not_say = "Prefer not to say"
    other = "Other"


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False, index=True)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    # Explicitly persist enum values instead of Python enum names so the ORM aligns with the uppercase Postgres type.
    region: Mapped[RegionEnum] = mapped_column(
        SQLEnum(
            RegionEnum,
            name="region_enum",
            values_callable=lambda enum_cls: [member.value for member in enum_cls],
            validate_strings=True,
        ),
        nullable=False,
    )
    gender: Mapped[Optional[GenderEnum]] = mapped_column(
        SQLEnum(GenderEnum, name="gender_enum"), nullable=True
    )
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    first_name: Mapped[Optional[str]] = mapped_column(String(120), nullable=True)
    last_name: Mapped[Optional[str]] = mapped_column(String(120), nullable=True)
    phone: Mapped[Optional[str]] = mapped_column(String(40), nullable=True)
    location: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    bio: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    linkedin: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    github: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    portfolio: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    profile_picture_url: Mapped[Optional[str]] = mapped_column(String(512), nullable=True)
    onboarding_stage: Mapped[Optional[OnboardingStage]] = mapped_column(
        SQLEnum(
            OnboardingStage,
            name="onboarding_stage_enum",
            values_callable=lambda enum_cls: [member.value for member in enum_cls],
            validate_strings=True,
        ),
        nullable=True,
    )
    onboarding_completed: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    onboarding_completed_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)

    sessions: Mapped[List["UserSession"]] = relationship(
        "UserSession", back_populates="user", cascade="all, delete-orphan", lazy="select"
    )
    resume_history: Mapped[List["ResumeHistory"]] = relationship(
        "ResumeHistory", back_populates="user", cascade="all, delete-orphan", lazy="select"
    )
    saved_jobs: Mapped[List["SavedJob"]] = relationship(
        "SavedJob", back_populates="user", cascade="all, delete-orphan", lazy="select"
    )
    analytics_events: Mapped[List["Analytics"]] = relationship(
        "Analytics", back_populates="user", cascade="all, delete-orphan", lazy="select"
    )
    settings: Mapped[Optional["UserSettings"]] = relationship(
        "UserSettings",
        back_populates="user",
        cascade="all, delete-orphan",
        lazy="select",
        uselist=False,
        single_parent=True,
    )
    interview_sessions: Mapped[List["InterviewSessionRecord"]] = relationship(
        "InterviewSessionRecord", back_populates="user", cascade="all, delete-orphan", lazy="select"
    )
    footprint_scans: Mapped[List["FootprintScan"]] = relationship(
        "FootprintScan", back_populates="user", cascade="all, delete-orphan", lazy="select"
    )
    portfolio_project_plans: Mapped[List["PortfolioProjectPlan"]] = relationship(
        "PortfolioProjectPlan", back_populates="user", cascade="all, delete-orphan", lazy="select"
    )
    job_match_history: Mapped[List["JobMatchHistory"]] = relationship(
        "JobMatchHistory", back_populates="user", cascade="all, delete-orphan", lazy="select"
    )
    onboarding_progress: Mapped[Optional["OnboardingProgress"]] = relationship(
        "OnboardingProgress",
        back_populates="user",
        cascade="all, delete-orphan",
        lazy="select",
        uselist=False,
        single_parent=True,
    )
    profile: Mapped[Optional["UserProfile"]] = relationship(
        "UserProfile",
        back_populates="user",
        cascade="all, delete-orphan",
        lazy="select",
        uselist=False,
        single_parent=True,
    )
    resume_feedback: Mapped[List["ResumeFeedback"]] = relationship(
        "ResumeFeedback", back_populates="user", cascade="all, delete-orphan", lazy="select"
    )

    def __repr__(self) -> str:  # pragma: no cover - debug helper
        return f"User(id={self.id}, email={self.email})"
