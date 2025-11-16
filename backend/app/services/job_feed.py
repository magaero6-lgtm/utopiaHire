from __future__ import annotations

import asyncio
import json
import re
from pathlib import Path
from typing import Iterable, List, Optional

import httpx

from ..schemas.jobs import JobListing
from .job_service import DATA_PATH

REMOTEOK_API_URL = "https://remoteok.com/api"
USER_AGENT = "UtopiaHireJobFetcher/1.0"
_HTML_TAG_RE = re.compile(r"<[^>]+>")


def _strip_html(value: str) -> str:
    cleaned = _HTML_TAG_RE.sub(" ", value)
    return " ".join(cleaned.split())


def _to_ascii(value: str) -> str:
    return value.encode("ascii", "ignore").decode("ascii").strip()


def _sanitize_description(text: str, limit: int = 600) -> str:
    if not text:
        return ""
    ascii_text = _to_ascii(_strip_html(text))
    if len(ascii_text) <= limit:
        return ascii_text
    return ascii_text[: limit - 3].rstrip() + "..."


def _matches_region(location: str, keywords: Optional[Iterable[str]]) -> bool:
    if not keywords:
        return True
    location_lower = location.lower()
    for keyword in keywords:
        if keyword.lower() in location_lower:
            return True
    return "remote" in location_lower


def _extract_skills(record: dict) -> tuple[List[str], List[str]]:
    raw_tags = record.get("tags") or record.get("technologies") or []
    skills = [_to_ascii(tag) for tag in raw_tags if isinstance(tag, str) and tag.strip()]
    if not skills:
        return [], []
    core = skills[:5]
    extras = skills[5:10]
    return core, extras


def _build_job(record: dict, region_keywords: Optional[Iterable[str]]) -> Optional[JobListing]:
    if "id" not in record:
        return None

    title = _to_ascii(record.get("position") or record.get("title") or "")
    company = _to_ascii(record.get("company") or "")
    description = _sanitize_description(record.get("description") or record.get("body") or "")
    location = _to_ascii(record.get("location") or record.get("region") or "Remote")

    if not title or not company or not description:
        return None
    if not _matches_region(location, region_keywords):
        return None

    required_skills, nice_to_have = _extract_skills(record)
    if not required_skills:
        # Use keywords field if tags missing
        keyword_source = record.get("keywords") or record.get("stack") or []
        required_skills = [
            _to_ascii(value)
            for value in keyword_source
            if isinstance(value, str) and value.strip()
        ][:5]

    if not required_skills:
        return None

    job_id = f"remoteok-{record['id']}"
    source_url_raw = record.get("url") or record.get("canonical_url")
    source_url = _to_ascii(source_url_raw) if isinstance(source_url_raw, str) else None
    apply_url_raw = record.get("apply_url") or record.get("apply_url_internal")
    if not apply_url_raw:
        apply_url_raw = source_url_raw or f"https://remoteok.com/remote-jobs/{record['id']}"
    apply_url = _to_ascii(apply_url_raw) if isinstance(apply_url_raw, str) else None

    if source_url is None and apply_url:
        source_url = apply_url

    return JobListing(
        job_id=job_id,
        title=title,
        company=company,
        location=location or "Remote",
        description=description,
        required_skills=required_skills,
        nice_to_have_skills=nice_to_have or None,
        apply_url=apply_url,
        source_url=source_url,
    )


async def fetch_remoteok_jobs(
    limit: int = 50,
    region_keywords: Optional[Iterable[str]] = None,
    timeout: float = 15.0,
) -> List[JobListing]:
    async with httpx.AsyncClient(timeout=timeout, headers={"User-Agent": USER_AGENT}) as client:
        response = await client.get(REMOTEOK_API_URL)
        response.raise_for_status()
        data = response.json()

    jobs: List[JobListing] = []
    for record in data:
        if not isinstance(record, dict):
            continue
        job = _build_job(record, region_keywords)
        if not job:
            continue
        jobs.append(job)
        if len(jobs) >= limit:
            break

    return jobs


def fetch_remoteok_jobs_sync(
    limit: int = 50,
    region_keywords: Optional[Iterable[str]] = None,
    timeout: float = 15.0,
) -> List[JobListing]:
    return asyncio.run(fetch_remoteok_jobs(limit=limit, region_keywords=region_keywords, timeout=timeout))


def write_jobs_to_file(jobs: List[JobListing], destination: Optional[str] = None) -> None:
    target_path = DATA_PATH if destination is None else destination
    path_obj = Path(target_path)
    path_obj.parent.mkdir(parents=True, exist_ok=True)

    payload = []
    for item in jobs:
        record = item.model_dump(mode="python")
        if record.get("nice_to_have_skills") is None:
            record["nice_to_have_skills"] = []
        payload.append(record)

    with open(path_obj, "w", encoding="utf-8") as handle:
        json.dump(payload, handle, indent=4)


__all__ = [
    "fetch_remoteok_jobs",
    "fetch_remoteok_jobs_sync",
    "write_jobs_to_file",
]
