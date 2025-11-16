from __future__ import annotations

from datetime import datetime
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field, field_validator

from ..models.onboarding import OnboardingStage
from .user import UserRead


class StageSubmission(BaseModel):
    stage: OnboardingStage = Field(..., description="Stage identifier being submitted")
    data: Dict[str, Any] = Field(default_factory=dict, description="Arbitrary payload captured for the stage")
    completed: bool = Field(
        default=True,
        description="Flag indicating the client considers the stage completed and wants to advance",
    )


class StageDefinition(BaseModel):
    key: OnboardingStage
    title: str
    headline: str
    description: str

    model_config = {"use_enum_values": True}


class OnboardingProgressRead(BaseModel):
    current_stage: OnboardingStage
    last_completed_stage: Optional[OnboardingStage] = None
    completed_stages: List[OnboardingStage] = Field(default_factory=list)
    responses: Dict[str, Any] = Field(default_factory=dict)
    is_complete: bool = False
    completed_at: Optional[datetime] = None
    stage_sequence: List[OnboardingStage] = Field(default_factory=list)
    next_stage: Optional[OnboardingStage] = None

    @field_validator("completed_stages", mode="before")
    @classmethod
    def _coerce_stage_list(cls, value: Any) -> List[OnboardingStage]:
        if not value:
            return []
        coerced: List[OnboardingStage] = []
        for item in value:
            if isinstance(item, OnboardingStage):
                coerced.append(item)
            else:
                coerced.append(OnboardingStage(item))
        return coerced

    @field_validator("last_completed_stage", "current_stage", "next_stage", mode="before")
    @classmethod
    def _coerce_stage(cls, value: Any) -> Optional[OnboardingStage]:
        if value is None or isinstance(value, OnboardingStage):
            return value
        return OnboardingStage(value)

    model_config = {
        "use_enum_values": True,
        "from_attributes": True,
    }


class StageSubmissionResponse(BaseModel):
    progress: OnboardingProgressRead
    user: UserRead

    model_config = {
        "use_enum_values": True,
    }
