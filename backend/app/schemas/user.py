from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import Optional

from pydantic import BaseModel, EmailStr, Field, field_validator

from ..models.user import GenderEnum, RegionEnum
from ..models.onboarding import OnboardingStage


class UserBase(BaseModel):
    email: EmailStr
    region: RegionEnum
    gender: Optional[GenderEnum] = None
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    phone: Optional[str] = None
    location: Optional[str] = None
    bio: Optional[str] = None
    linkedin: Optional[str] = None
    github: Optional[str] = None
    portfolio: Optional[str] = None
    profile_picture_url: Optional[str] = None


class UserCreate(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8)
    region: RegionEnum
    gender: Optional[GenderEnum] = None

    @field_validator("gender", mode="before")
    @classmethod
    def empty_gender_to_none(cls, v):
        if v == "":
            return None
        return v


class UserRead(UserBase):
    id: int
    created_at: datetime
    is_active: bool
    onboarding_stage: Optional[OnboardingStage] = None
    onboarding_completed: bool
    onboarding_completed_at: Optional[datetime] = None
    
    model_config = {
        "from_attributes": True,
        "use_enum_values": True,
    }


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserUpdate(UserBase):
    is_active: Optional[bool] = None


class ProfileUpdate(BaseModel):
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    phone: Optional[str] = None
    location: Optional[str] = None
    bio: Optional[str] = None
    linkedin: Optional[str] = None
    github: Optional[str] = None
    portfolio: Optional[str] = None
    profile_picture_url: Optional[str] = None


class PasswordChange(BaseModel):
    current_password: str
    new_password: str = Field(min_length=8)


class ThemeMode(str, Enum):
    auto = "auto"
    light = "light"
    dark = "dark"


class UserSettings(BaseModel):
    """User preferences and settings"""
    email_notifications: bool = True
    interview_reminders: bool = True
    job_recommendations: bool = True
    daily_digest: bool = False
    theme: ThemeMode = ThemeMode.auto
    store_resume_history: bool = False
    store_interview_history: bool = False
    store_job_matches: bool = False
    store_portfolio_projects: bool = False
    store_footprint_scans: bool = False

    model_config = {
        "from_attributes": True
    }


class UserSettingsUpdate(BaseModel):
    email_notifications: Optional[bool] = None
    interview_reminders: Optional[bool] = None
    job_recommendations: Optional[bool] = None
    daily_digest: Optional[bool] = None
    theme: Optional[ThemeMode] = None
    store_resume_history: Optional[bool] = None
    store_interview_history: Optional[bool] = None
    store_job_matches: Optional[bool] = None
    store_portfolio_projects: Optional[bool] = None
    store_footprint_scans: Optional[bool] = None

    @field_validator("theme", mode="before")
    @classmethod
    def validate_theme(cls, value):
        if value is None or isinstance(value, ThemeMode):
            return value
        if isinstance(value, str):
            lower_value = value.lower()
            upper_key = lower_value.upper()
            if upper_key in ThemeMode.__members__:
                return ThemeMode[upper_key]
            for mode in ThemeMode:
                if lower_value == mode.value:
                    return mode
        raise ValueError("Unsupported theme value")
