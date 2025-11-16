"""
Job Aggregator Service

Fetches real jobs from multiple job board APIs (RemoteOK, Remotive).
Replaces static sample_jobs.json with live job data.

Benefits:
- Real job opportunities for users
- Up-to-date listings (refreshed daily)
- Match scoring based on UserContext
- Caching for performance
"""
import asyncio
import logging
from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Dict, List, Optional
from urllib.parse import urlencode

import httpx

from ..core.config import get_settings

settings = get_settings()
logger = logging.getLogger(__name__)


@dataclass
class JobListing:
    """Standardized job listing across all sources"""
    id: str
    title: str
    company: str
    location: str
    description: str
    tags: List[str]
    salary_min: Optional[int] = None
    salary_max: Optional[int] = None
    currency: str = "USD"
    job_type: str = "Full-time"
    is_remote: bool = True
    url: str = ""
    posted_date: Optional[datetime] = None
    source: str = "unknown"
    logo_url: Optional[str] = None
    match_score: float = 0.0  # 0-100, calculated based on user context


class RemoteOKAPI:
    """
    RemoteOK API Client
    
    Free API: https://remoteok.com/api
    No API key required
    Rate limit: ~10 requests/minute
    """
    
    BASE_URL = "https://remoteok.com/api"
    
    @staticmethod
    async def fetch_jobs(limit: int = 50) -> List[JobListing]:
        """
        Fetch jobs from RemoteOK.
        
        Args:
            limit: Maximum number of jobs to fetch
        
        Returns:
            List of JobListing objects
        """
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                # RemoteOK doesn't need parameters, returns JSON array
                response = await client.get(
                    RemoteOKAPI.BASE_URL,
                    headers={"User-Agent": "UtopiaHire/1.0"}
                )
                response.raise_for_status()
                
                data = response.json()
                
                # First item is metadata, skip it
                if isinstance(data, list) and len(data) > 0:
                    data = data[1:]  # Skip first item
                
                jobs = []
                for item in data[:limit]:
                    try:
                        job = RemoteOKAPI._parse_job(item)
                        if job:
                            jobs.append(job)
                    except Exception as e:
                        logger.warning(f"Failed to parse RemoteOK job: {e}")
                        continue
                
                logger.info(f"Fetched {len(jobs)} jobs from RemoteOK")
                return jobs
                
        except Exception as e:
            logger.error(f"RemoteOK API error: {e}")
            return []
    
    @staticmethod
    def _parse_job(data: Dict) -> Optional[JobListing]:
        """Parse RemoteOK job data into JobListing"""
        if not data.get("id") or not data.get("position"):
            return None
        
        # Parse salary
        salary_min = None
        salary_max = None
        salary_str = data.get("salary", "")
        if salary_str:
            # RemoteOK uses format like "$80k-$120k"
            import re
            salary_match = re.findall(r'\$?([\d,]+)k?', str(salary_str))
            if len(salary_match) >= 2:
                try:
                    salary_min = int(salary_match[0].replace(",", "")) * 1000
                    salary_max = int(salary_match[1].replace(",", "")) * 1000
                except ValueError:
                    pass
        
        # Parse tags
        tags = []
        if data.get("tags"):
            tags = [str(tag) for tag in data["tags"] if tag]
        
        # Parse location
        location = data.get("location", "Remote")
        if not location or location == "":
            location = "Remote Worldwide"
        
        # Parse posted date
        posted_date = None
        if data.get("date"):
            try:
                # RemoteOK uses epoch timestamp
                posted_date = datetime.fromtimestamp(int(data["date"]))
            except (ValueError, TypeError):
                pass
        
        return JobListing(
            id=f"remoteok_{data['id']}",
            title=data.get("position", "").strip(),
            company=data.get("company", "Unknown").strip(),
            location=location,
            description=data.get("description", "")[:500],  # Truncate for performance
            tags=tags,
            salary_min=salary_min,
            salary_max=salary_max,
            currency="USD",
            job_type="Full-time",
            is_remote=True,
            url=data.get("url", f"https://remoteok.com/l/{data['id']}"),
            posted_date=posted_date,
            source="RemoteOK",
            logo_url=data.get("company_logo"),
        )


class RemotiveAPI:
    """
    Remotive API Client
    
    Free API: https://remotive.com/api/remote-jobs
    No API key required
    Rate limit: Reasonable use
    """
    
    BASE_URL = "https://remotive.com/api/remote-jobs"
    
    @staticmethod
    async def fetch_jobs(
        category: Optional[str] = None,
        limit: int = 50
    ) -> List[JobListing]:
        """
        Fetch jobs from Remotive.
        
        Args:
            category: Job category filter (software-dev, data, etc.)
            limit: Maximum number of jobs
        
        Returns:
            List of JobListing objects
        """
        try:
            params = {}
            if category:
                params["category"] = category
            if limit:
                params["limit"] = limit
            
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.get(
                    RemotiveAPI.BASE_URL,
                    params=params,
                    headers={"User-Agent": "UtopiaHire/1.0"}
                )
                response.raise_for_status()
                
                data = response.json()
                jobs_data = data.get("jobs", [])
                
                jobs = []
                for item in jobs_data[:limit]:
                    try:
                        job = RemotiveAPI._parse_job(item)
                        if job:
                            jobs.append(job)
                    except Exception as e:
                        logger.warning(f"Failed to parse Remotive job: {e}")
                        continue
                
                logger.info(f"Fetched {len(jobs)} jobs from Remotive")
                return jobs
                
        except Exception as e:
            logger.error(f"Remotive API error: {e}")
            return []
    
    @staticmethod
    def _parse_job(data: Dict) -> Optional[JobListing]:
        """Parse Remotive job data into JobListing"""
        if not data.get("id") or not data.get("title"):
            return None
        
        # Parse salary
        salary_min = data.get("salary_min")
        salary_max = data.get("salary_max")
        
        # Parse tags (Remotive calls them "tags")
        tags = []
        if data.get("tags"):
            tags = [str(tag) for tag in data["tags"] if tag]
        
        # Add category as tag
        if data.get("category"):
            tags.insert(0, data["category"])
        
        # Parse location
        location = data.get("candidate_required_location", "Remote Worldwide")
        
        # Parse posted date
        posted_date = None
        if data.get("publication_date"):
            try:
                posted_date = datetime.fromisoformat(
                    data["publication_date"].replace("Z", "+00:00")
                )
            except (ValueError, TypeError):
                pass
        
        return JobListing(
            id=f"remotive_{data['id']}",
            title=data.get("title", "").strip(),
            company=data.get("company_name", "Unknown").strip(),
            location=location,
            description=data.get("description", "")[:500],
            tags=tags,
            salary_min=int(salary_min) if salary_min else None,
            salary_max=int(salary_max) if salary_max else None,
            currency="USD",
            job_type=data.get("job_type", "Full-time"),
            is_remote=True,
            url=data.get("url", ""),
            posted_date=posted_date,
            source="Remotive",
            logo_url=data.get("company_logo"),
        )


class JobAggregator:
    """
    Aggregates jobs from multiple sources and removes duplicates.
    """
    
    # Cache jobs for 1 hour
    _cache: Optional[List[JobListing]] = None
    _cache_time: Optional[datetime] = None
    _cache_duration = timedelta(hours=1)
    
    @staticmethod
    async def fetch_all(
        limit_per_source: int = 30,
        use_cache: bool = True
    ) -> List[JobListing]:
        """
        Fetch jobs from all sources and deduplicate.
        
        Args:
            limit_per_source: Max jobs per API
            use_cache: Use cached results if available
        
        Returns:
            List of deduplicated JobListing objects
        """
        # Check cache
        if use_cache and JobAggregator._cache and JobAggregator._cache_time:
            age = datetime.now() - JobAggregator._cache_time
            if age < JobAggregator._cache_duration:
                logger.info(f"Using cached jobs ({len(JobAggregator._cache)} jobs)")
                return JobAggregator._cache
        
        # Fetch from all sources in parallel
        logger.info("Fetching jobs from all sources...")
        
        results = await asyncio.gather(
            RemoteOKAPI.fetch_jobs(limit=limit_per_source),
            RemotiveAPI.fetch_jobs(category="software-dev", limit=limit_per_source),
            return_exceptions=True
        )
        
        # Combine results
        all_jobs = []
        for result in results:
            if isinstance(result, list):
                all_jobs.extend(result)
            elif isinstance(result, Exception):
                logger.error(f"Source fetch failed: {result}")
        
        # Deduplicate by company + title
        seen = set()
        unique_jobs = []
        
        for job in all_jobs:
            key = (job.company.lower(), job.title.lower())
            if key not in seen:
                seen.add(key)
                unique_jobs.append(job)
        
        # Update cache
        JobAggregator._cache = unique_jobs
        JobAggregator._cache_time = datetime.now()
        
        logger.info(f"Aggregated {len(unique_jobs)} unique jobs from {len(results)} sources")
        return unique_jobs
    
    @staticmethod
    def calculate_match_score(
        job: JobListing,
        target_role: Optional[str] = None,
        skills: Optional[List[str]] = None,
        experience_level: Optional[str] = None,
    ) -> float:
        """
        Calculate match score (0-100) between job and user profile.
        
        Args:
            job: JobListing to score
            target_role: User's target role
            skills: User's skills
            experience_level: User's experience level
        
        Returns:
            Match score (0-100)
        """
        score = 0.0
        max_score = 100.0
        
        # Role match (40 points)
        if target_role:
            role_lower = target_role.lower()
            title_lower = job.title.lower()
            
            if role_lower in title_lower or title_lower in role_lower:
                score += 40
            elif any(word in title_lower for word in role_lower.split()):
                score += 20
        
        # Skills match (40 points)
        if skills and job.tags:
            skills_lower = [s.lower() for s in skills]
            tags_lower = [t.lower() for t in job.tags]
            
            matches = sum(1 for skill in skills_lower if any(skill in tag for tag in tags_lower))
            score += min(matches * 8, 40)  # Up to 40 points
        
        # Experience level match (20 points)
        if experience_level:
            title_lower = job.title.lower()
            level_lower = experience_level.lower()
            
            if "senior" in level_lower and "senior" in title_lower:
                score += 20
            elif "junior" in level_lower and ("junior" in title_lower or "entry" in title_lower):
                score += 20
            elif "lead" in level_lower and ("lead" in title_lower or "principal" in title_lower):
                score += 20
            else:
                score += 10  # Partial points
        
        return min(score, max_score)
    
    @staticmethod
    def clear_cache():
        """Clear the job cache (useful for testing)"""
        JobAggregator._cache = None
        JobAggregator._cache_time = None
