from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel


class ResumeAnalyzeResponse(BaseModel):
    score: float
    detected_skills: List[str]
    organization_notes: List[str]
    improvement_tips: List[str]
    notable_highlights: List[str]
    risk_flags: List[str]
    rewritten_summary: str
    extracted_text_excerpt: str


class ResumeHistoryItem(BaseModel):
    id: int
    created_at: datetime
    score: float
    detected_skills: List[str]
    improvement_tips: List[str]
    rewritten_summary: str
    
    model_config = {
        "from_attributes": True
    }


class EnhancedResumeListSection(BaseModel):
    title: str = ""
    items: List[str] = []

    model_config = {"extra": "ignore"}


class EnhancedResumeExperience(BaseModel):
    role: str = ""
    company: Optional[str] = None
    location: Optional[str] = None
    dates: Optional[str] = None
    bullets: List[str] = []

    model_config = {"extra": "ignore"}


class EnhancedResumeDocument(BaseModel):
    full_name: Optional[str] = None
    headline: Optional[str] = None
    summary: str = ""
    core_skills: List[str] = []
    experience: List[EnhancedResumeExperience] = []
    projects: List[EnhancedResumeListSection] = []
    education: List[EnhancedResumeListSection] = []
    extras: List[EnhancedResumeListSection] = []

    model_config = {"extra": "ignore"}


class ResumeRewriteChange(BaseModel):
    section: str
    reasoning: str
    before: Optional[str] = None
    after: Optional[str] = None


class ResumeDesignPreview(BaseModel):
    html: str
    css: str
    style_key: str
    style_label: str
    change_summary: str
    changes: List[ResumeRewriteChange]
