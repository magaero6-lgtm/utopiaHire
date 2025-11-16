from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import List, Optional, Sequence, Set, Tuple

from sqlalchemy.ext.asyncio import AsyncSession

from ..schemas.jobs import JobListing, JobMatchResponse, JobPreferenceProfile
from .job_aggregator import JobAggregator, JobListing as AggregatorJobListing
from .user_context_service import UserContextService

logger = logging.getLogger(__name__)

DATA_PATH = Path(__file__).resolve().parents[1] / "data" / "sample_jobs.json"

_JOB_CACHE: Optional[List[JobListing]] = None
_JOB_CACHE_MTIME: Optional[float] = None


def load_jobs(force_reload: bool = False) -> List[JobListing]:
    """Return cached jobs, reloading from disk when requested or changed."""
    global _JOB_CACHE, _JOB_CACHE_MTIME

    try:
        current_mtime = DATA_PATH.stat().st_mtime
    except FileNotFoundError as exc:  # pragma: no cover - defensive guard
        raise RuntimeError(f"Job data file missing: {DATA_PATH}") from exc

    if force_reload or _JOB_CACHE is None or _JOB_CACHE_MTIME != current_mtime:
        with DATA_PATH.open("r", encoding="utf-8") as f:
            items = json.load(f)
        _JOB_CACHE = [JobListing(**item) for item in items]
        _JOB_CACHE_MTIME = current_mtime

    return list(_JOB_CACHE)


def reload_job_cache() -> None:
    """Explicitly refresh the in-memory job cache."""
    load_jobs(force_reload=True)


def _normalize(skill: str) -> str:
    return skill.lower().strip()


def _collect_job_skill_set(job: JobListing) -> Set[str]:
    skills = {_normalize(skill) for skill in job.required_skills}
    if job.nice_to_have_skills:
        skills.update(_normalize(skill) for skill in job.nice_to_have_skills)
    return skills


def _infer_work_mode(job: JobListing) -> str:
    location = (job.location or "").lower()
    if "hybrid" in location and "remote" in location:
        return "hybrid"
    if "remote" in location:
        return "remote"
    if "hybrid" in location:
        return "hybrid"
    return "onsite"


def _preference_bonus(job: JobListing, preferences: Optional[JobPreferenceProfile]) -> Tuple[float, List[str]]:
    if not preferences:
        return 0.0, []

    bonus = 0.0
    hits: List[str] = []
    title_lower = job.title.lower()
    company_lower = job.company.lower()
    location_lower = (job.location or "").lower()
    job_skills = _collect_job_skill_set(job)

    preferred_titles = [term.lower() for term in preferences.preferred_titles or [] if term]
    if preferred_titles and any(term in title_lower for term in preferred_titles):
        bonus += 0.1
        hits.append("Preferred title keyword")

    preferred_companies = {term.lower() for term in preferences.preferred_companies or [] if term}
    if preferred_companies and company_lower in preferred_companies:
        bonus += 0.05
        hits.append("Preferred company")

    focus_terms = {term.lower() for term in preferences.focus_tags or [] if term}
    if focus_terms and job_skills.intersection(focus_terms):
        bonus += 0.05
        hits.append("Matches focus tags")

    preferred_locations = [term.lower() for term in preferences.preferred_locations or [] if term]
    if preferred_locations and any(term in location_lower for term in preferred_locations):
        bonus += 0.04
        hits.append("Preferred location")

    work_mode_preferences = {term.lower() for term in preferences.work_modes or [] if term}
    if work_mode_preferences:
        mode = _infer_work_mode(job)
        if mode in work_mode_preferences:
            bonus += 0.03
            hits.append(f"{mode.title()} preference matched")

    must_have = {term.lower() for term in preferences.must_have_skills or [] if term}
    if must_have and must_have.issubset(job_skills):
        bonus += 0.07
        hits.append("Contains must-have skills")

    return bonus, hits


def compute_match_score(
    user_skills: Sequence[str],
    job: JobListing,
    preferences: Optional[JobPreferenceProfile] = None,
) -> JobMatchResponse:
    normalized_user = {_normalize(skill) for skill in user_skills}
    job_skills = {_normalize(skill) for skill in job.required_skills}
    nice_skills = {_normalize(skill) for skill in job.nice_to_have_skills or []}

    exact_matches = normalized_user.intersection(job_skills)
    partial_matches = normalized_user.intersection(nice_skills)

    if job_skills:
        exact_score = len(exact_matches) / len(job_skills)
    else:
        exact_score = 0.0
    if nice_skills:
        partial_score = len(partial_matches) / len(nice_skills)
    else:
        partial_score = 0.0

    base_score = (0.7 * exact_score) + (0.3 * partial_score)
    preference_bonus, preference_hits = _preference_bonus(job, preferences)
    final_score = round(max(0.0, min(1.0, base_score + preference_bonus)), 3)

    missing_skills = [skill for skill in job.required_skills if _normalize(skill) not in exact_matches]

    explanation_parts = [
        f"Matched {len(exact_matches)} core skills and {len(partial_matches)} complementary skills."
    ]
    if preference_hits:
        explanation_parts.append("Preference alignment: " + ", ".join(preference_hits) + ".")
    explanation = " ".join(explanation_parts)

    return JobMatchResponse(
        job=job,
        match_score=final_score,
        matched_skills=sorted(list(exact_matches.union(partial_matches))),
        missing_skills=missing_skills,
        explanation=explanation,
    )


def get_top_matches(
    user_skills: Sequence[str],
    region: Optional[str],
    preferences: Optional[JobPreferenceProfile] = None,
    limit: int = 10,
) -> List[JobMatchResponse]:
    jobs = load_jobs()
    region_lower = (region or "").lower()

    excluded_title_terms = {
        _normalize(term)
        for term in (preferences.excluded_titles if preferences else [])
        if term
    }
    excluded_companies = {
        _normalize(term)
        for term in (preferences.excluded_companies if preferences else [])
        if term
    }
    must_have_skills = {
        _normalize(term)
        for term in (preferences.must_have_skills if preferences else [])
        if term
    }
    preferred_locations = {
        _normalize(term)
        for term in (preferences.preferred_locations if preferences else [])
        if term
    }
    work_mode_filters = {
        _normalize(term)
        for term in (preferences.work_modes if preferences else [])
        if term
    }

    filtered_jobs: List[JobListing] = []
    for job in jobs:
        location_lower = (job.location or "").lower()
        location_match = False
        if "remote" in location_lower or not region_lower:
            location_match = True
        if region_lower and region_lower in location_lower:
            location_match = True
        if preferred_locations and any(term in location_lower for term in preferred_locations):
            location_match = True
        if not location_match:
            continue

        title_lower = job.title.lower()
        if excluded_title_terms and any(term in title_lower for term in excluded_title_terms):
            continue

        company_lower = job.company.lower()
        if excluded_companies and company_lower in excluded_companies:
            continue

        job_skill_set = _collect_job_skill_set(job)
        if must_have_skills and not must_have_skills.issubset(job_skill_set):
            continue

        if work_mode_filters:
            mode = _infer_work_mode(job)
            if mode not in work_mode_filters:
                continue

        filtered_jobs.append(job)

    scored = [compute_match_score(user_skills, job, preferences) for job in filtered_jobs]
    scored.sort(key=lambda item: item.match_score, reverse=True)
    return scored[:limit]


# ============================================================================
# NEW: Real Job Board Integration
# ============================================================================

async def get_real_jobs(
    user_id: Optional[int] = None,
    db: Optional[AsyncSession] = None,
    limit: int = 20,
    use_cache: bool = True
) -> List[dict]:
    """
    Fetch real jobs from job board APIs (RemoteOK, Remotive).
    
    Replaces sample_jobs.json with live job data.
    Calculates match scores based on UserContext if user_id provided.
    
    Args:
        user_id: User ID for personalized matching (optional)
        db: Database session (required if user_id provided)
        limit: Maximum number of jobs to return
        use_cache: Use cached jobs (refreshed hourly)
    
    Returns:
        List of job dicts with match scores
    """
    # Fetch jobs from aggregator
    jobs = await JobAggregator.fetch_all(
        limit_per_source=30,
        use_cache=use_cache
    )
    
    # Get user context for personalization
    if user_id and db:
        try:
            context = await UserContextService.get_context(user_id, db)
            
            if context:
                # Calculate match scores for each job
                for job in jobs:
                    job.match_score = JobAggregator.calculate_match_score(
                        job,
                        target_role=context.target_role,
                        skills=context.technical_skills,
                        experience_level=context.experience_description
                    )
                
                # Sort by match score (highest first)
                jobs.sort(key=lambda j: j.match_score, reverse=True)
                
                logger.info(f"Personalized {len(jobs)} jobs for user {user_id}")
        except Exception as e:
            logger.warning(f"Failed to personalize jobs for user {user_id}: {e}")
    
    # Convert to dict format for API response
    result = []
    for job in jobs[:limit]:
        result.append({
            "id": job.id,
            "title": job.title,
            "company": job.company,
            "location": job.location,
            "description": job.description,
            "tags": job.tags,
            "salary_min": job.salary_min,
            "salary_max": job.salary_max,
            "currency": job.currency,
            "job_type": job.job_type,
            "is_remote": job.is_remote,
            "url": job.url,
            "posted_date": job.posted_date.isoformat() if job.posted_date else None,
            "source": job.source,
            "logo_url": job.logo_url,
            "match_score": round(job.match_score, 1) if job.match_score > 0 else None,
        })
    
    return result


async def refresh_job_cache() -> int:
    """
    Manually refresh the job cache.
    
    Returns:
        Number of jobs fetched
    """
    JobAggregator.clear_cache()
    jobs = await JobAggregator.fetch_all(use_cache=False)
    return len(jobs)
