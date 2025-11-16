from __future__ import annotations

from datetime import datetime
from typing import List, Literal, Optional

from pydantic import BaseModel, Field


class ProjectSuggestion(BaseModel):
    title: str
    description: str
    tech_stack: List[str] = Field(default_factory=list)
    difficulty: str
    outcome: str
    why_market_relevant: str


class ProjectSuggestionRequest(BaseModel):
    mode: Literal["enhance", "explore"] = "enhance"
    primary_skills: List[str] = Field(default_factory=list)
    target_roles: List[str] = Field(default_factory=list)
    industry_focus: Optional[str] = None


class ProjectSuggestionResponse(BaseModel):
    mode: str
    coaching: str
    suggestions: List[ProjectSuggestion]


class ProjectHelpRequest(BaseModel):
    mode: Literal["enhance", "explore"] = "enhance"
    title: str
    description: str
    tech_stack: List[str] = Field(default_factory=list)
    difficulty: Optional[str] = None
    outcome: Optional[str] = None


class ProjectHelpResponse(BaseModel):
    title: str
    steps: List[str]
    tips: List[str]


class SavedProjectCreate(BaseModel):
    mode: str
    title: str
    description: str
    tech_stack: List[str] = Field(default_factory=list)
    difficulty: Optional[str] = None
    outcome: Optional[str] = None
    steps: List[str] = Field(default_factory=list)
    tips: List[str] = Field(default_factory=list)


class SavedProjectRead(BaseModel):
    id: int
    user_id: int
    mode: str
    title: str
    description: Optional[str]
    tech_stack: List[str]
    difficulty: Optional[str]
    outcome: Optional[str]
    steps: List[str]
    tips: List[str]
    created_at: datetime

    class Config:
        from_attributes = True
        orm_mode = True
