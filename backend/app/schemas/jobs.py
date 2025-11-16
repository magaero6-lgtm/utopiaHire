from typing import List, Optional

from pydantic import BaseModel


class JobPreferenceProfile(BaseModel):
    preferred_titles: Optional[List[str]] = None
    preferred_locations: Optional[List[str]] = None
    preferred_companies: Optional[List[str]] = None
    excluded_titles: Optional[List[str]] = None
    excluded_companies: Optional[List[str]] = None
    must_have_skills: Optional[List[str]] = None
    focus_tags: Optional[List[str]] = None
    work_modes: Optional[List[str]] = None


class JobMatchRequest(BaseModel):
    skills: List[str]
    region: Optional[str] = None
    preferences: Optional[JobPreferenceProfile] = None


class JobListing(BaseModel):
    job_id: str
    title: str
    company: str
    location: str | None = None
    description: str
    required_skills: List[str]
    nice_to_have_skills: List[str] | None = None
    apply_url: str | None = None
    source_url: str | None = None


class JobMatchResponse(BaseModel):
    job: JobListing
    match_score: float
    matched_skills: List[str]
    missing_skills: List[str]
    explanation: str
