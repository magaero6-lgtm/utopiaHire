from __future__ import annotations

import asyncio
import io
import json
import logging
import re
import textwrap
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

import httpx
from jinja2 import Environment, FileSystemLoader, TemplateNotFound, select_autoescape
from jinja2 import utils as html_utils
from pydantic import ValidationError
from sqlalchemy.ext.asyncio import AsyncSession

from ..core.config import get_settings
from ..data.resume_examples import (
    ALL_EXAMPLES,
    ROLE_KEYWORDS,
    ResumeBulletExample,
    get_all_examples,
)
from ..models.resume import ResumeHistory
from ..models.user import User
from ..schemas.resume import (
    EnhancedResumeDocument,
    EnhancedResumeExperience,
    EnhancedResumeListSection,
    ResumeDesignPreview,
    ResumeRewriteChange,
)
from .resume.analysis import (
    as_list,
    derive_risk_flags,
    detect_skills,
    extract_positive_highlights,
    extract_sections,
    generate_improvement_tips,
    has_bullets,
    has_metrics,
    merge_unique,
    normalize_ai_resume_payload,
    normalize_experience,
    normalize_sections,
    rank_detected_skills,
    safe_str,
    score_resume,
)
from .resume.constants import DEFAULT_RESUME_TEMPLATE, RESUME_STYLE_PRESETS, RESUME_STYLE_THEMES

try:
    from weasyprint import CSS, HTML  # type: ignore
except Exception:  # pragma: no cover - optional dependency
    CSS = HTML = None  # type: ignore[assignment]
    _WEASYPRINT_AVAILABLE = False
else:
    _WEASYPRINT_AVAILABLE = True

logger = logging.getLogger(__name__)
settings = get_settings()

TEMPLATE_DIR = Path(__file__).resolve().parent.parent / "templates"
TEMPLATE_ENV = Environment(
    loader=FileSystemLoader(str(TEMPLATE_DIR)),
    autoescape=select_autoescape(["html", "xml"]),
)

_as_list = as_list
_merge_unique = merge_unique
_safe_str = safe_str
_normalize_ai_resume_payload = normalize_ai_resume_payload
_normalize_experience = normalize_experience
_normalize_sections = normalize_sections
_rank_detected_skills = rank_detected_skills
_extract_sections = extract_sections
_extract_positive_highlights = extract_positive_highlights
_has_metrics = has_metrics
_has_bullets = has_bullets
_derive_risk_flags = derive_risk_flags


def _prepare_enhanced_payload(raw_payload: Dict[str, Any]) -> Dict[str, Any]:
    normalized = _normalize_ai_resume_payload(raw_payload)
    if not isinstance(normalized, dict):
        return {}

    payload = dict(normalized)

    payload["full_name"] = _safe_str(payload.get("full_name"))
    payload["headline"] = _safe_str(payload.get("headline"))
    payload["summary"] = _safe_str(payload.get("summary")) or ""
    payload["core_skills"] = _as_list(payload.get("core_skills"))
    payload["experience"] = _normalize_experience(payload.get("experience"))
    payload["projects"] = _normalize_sections(payload.get("projects") or payload.get("project_highlights"))
    payload["education"] = _normalize_sections(payload.get("education"))
    payload["extras"] = _normalize_sections(payload.get("extras") or payload.get("additional"))

    return payload


def _trim_for_model(text: str, limit: int = 6000) -> str:
    cleaned = text.replace("\x00", " ").strip()
    if len(cleaned) <= limit:
        return cleaned
    return cleaned[:limit] + "\n...[truncated]"


def _fix_bullet_point(bullet: str) -> str:
    """
    Post-processing to fix common LLM mistakes in bullet points.
    
    Fixes:
    - Removes leading gerunds (-ing words) and replaces with past tense
    - Ensures bullets start with capital letter
    - Removes incomplete fragments
    - Ensures proper punctuation
    
    Args:
        bullet: Original bullet point text
    
    Returns:
        Fixed bullet point text, or empty string if it's a fragment that can't be fixed
    """
    if not bullet or not isinstance(bullet, str):
        return bullet
    
    original_bullet = bullet
    bullet = bullet.strip()
    if not bullet:
        return bullet
    
    # CRITICAL: Detect and REMOVE complete fragments (bullets without action verbs)
    bullet_lower = bullet.lower()
    
    # Check if bullet starts with common fragment patterns - these are UNFIXABLE
    fragment_patterns = [
        r'^app into',
        r'^platform (for|to)',
        r'^system (for|to)',
        r'^scaled to',
        r'^improving',
        r'^boosting',
        r'^increasing',
        r'^reducing',
        r'^enhancing',
        r'^optimizing',
    ]
    
    for pattern in fragment_patterns:
        if re.match(pattern, bullet_lower):
            logger.warning("🗑️ REMOVING FRAGMENT: '%s'", bullet[:60])
            return ""  # Return empty string to signal removal
    
    # Check if bullet starts with a proper action verb
    action_verbs = [
        'architected', 'built', 'created', 'developed', 'designed', 'implemented',
        'led', 'managed', 'optimized', 'improved', 'increased', 'reduced',
        'established', 'launched', 'deployed', 'migrated', 'refactored',
        'engineered', 'automated', 'configured', 'integrated', 'delivered',
        'spearheaded', 'pioneered', 'streamlined', 'enhanced', 'transformed'
    ]
    
    starts_with_verb = any(bullet_lower.startswith(verb) for verb in action_verbs)
    
    if not starts_with_verb:
        # Try to add a verb if it's missing
        if bullet_lower.startswith('restful api'):
            bullet = 'Built ' + bullet
        elif bullet_lower.startswith('microservice'):
            bullet = 'Architected ' + bullet
        elif bullet_lower.startswith('database') or bullet_lower.startswith('queries'):
            bullet = 'Optimized ' + bullet
        else:
            # Can't fix - it's a fragment
            logger.warning("🗑️ REMOVING FRAGMENT (no verb): '%s'", bullet[:60])
            return ""
    
    # Common gerund → past tense mappings (for bullets that slip through)
    gerund_fixes = {
        r'^boosting\b': 'Generated',
        r'^scaling\b': 'Scaled',
        r'^documenting\b': 'Documented',
        r'^improving\b': 'Improved',
        r'^building\b': 'Built',
        r'^creating\b': 'Created',
        r'^developing\b': 'Developed',
        r'^implementing\b': 'Implemented',
        r'^designing\b': 'Designed',
        r'^architecting\b': 'Architected',
        r'^optimizing\b': 'Optimized',
        r'^leading\b': 'Led',
        r'^managing\b': 'Managed',
        r'^reducing\b': 'Reduced',
        r'^increasing\b': 'Increased',
    }
    
    # Apply gerund fixes (case-insensitive)
    for pattern, replacement in gerund_fixes.items():
        if re.match(pattern, bullet_lower):
            bullet = re.sub(pattern, replacement, bullet, flags=re.IGNORECASE)
            logger.info("✏️ FIXED GERUND: '%s' → '%s'", original_bullet[:60], bullet[:60])
    
    # Ensure capitalization
    if bullet and bullet[0].islower():
        bullet = bullet[0].upper() + bullet[1:]
    
    # Ensure no trailing periods (we'll handle that consistently later)
    bullet = bullet.rstrip('.')
    
    return bullet


def _clean_experience_bullets(experience_list: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Clean and validate all bullets in experience entries.
    
    Args:
        experience_list: List of experience dictionaries
    
    Returns:
        Cleaned experience list with fragments removed
    """
    cleaned = []
    for exp in experience_list:
        if not isinstance(exp, dict):
            continue
        
        bullets = exp.get('bullets', [])
        if not isinstance(bullets, list):
            bullets = []
        
        original_count = len(bullets)
        
        # Fix each bullet
        fixed_bullets = []
        for bullet in bullets:
            if isinstance(bullet, str) and bullet.strip():
                fixed = _fix_bullet_point(bullet)
                # Only keep if:
                # 1. Not empty (fragment was removed)
                # 2. Has at least 5 words (meaningful content)
                # 3. Doesn't start with lowercase (incomplete)
                if fixed and len(fixed.split()) >= 5 and fixed[0].isupper():
                    fixed_bullets.append(fixed)
        
        removed_count = original_count - len(fixed_bullets)
        if removed_count > 0:
            logger.info("🧹 Cleaned %d fragment(s) from '%s' role", removed_count, exp.get('role', 'Unknown'))
        
        # Update experience with fixed bullets
        exp_copy = dict(exp)
        exp_copy['bullets'] = fixed_bullets
        cleaned.append(exp_copy)
    
    return cleaned


def _retrieve_relevant_examples(
    resume_text: str,
    detected_skills: Sequence[str],
    limit: int = 8
) -> List[str]:
    """
    RAG (Retrieval-Augmented Generation) function to find relevant resume bullet examples.
    
    This function implements semantic matching to retrieve the most relevant example bullets
    from our curated database. Examples are scored based on:
    1. Role/job title match (extracted from resume text)
    2. Technology/skill overlap with detected skills
    3. Achievement type relevance
    
    Retrieved examples are injected into the LLM prompt to provide concrete patterns
    for the model to follow, significantly improving output quality.
    
    Args:
        resume_text: The original resume text
        detected_skills: List of detected technical skills
        limit: Maximum number of examples to retrieve (default: 8)
    
    Returns:
        List of example bullet strings, ordered by relevance
    
    Example:
        >>> examples = _retrieve_relevant_examples(
        ...     "Software Engineer with Python and Django experience",
        ...     ["Python", "Django", "PostgreSQL"],
        ...     limit=5
        ... )
        >>> len(examples)
        5
    """
    resume_lower = resume_text.lower()
    skills_lower = [s.lower() for s in detected_skills]
    
    # Extract likely role from resume text
    detected_role = None
    for role, keywords in ROLE_KEYWORDS.items():
        if any(keyword in resume_lower for keyword in keywords):
            detected_role = role
            break
    
    # Score each example by relevance
    scored_examples: List[Tuple[int, ResumeBulletExample]] = []
    
    for example in ALL_EXAMPLES:
        score = 0
        
        # Role match (highest weight)
        if detected_role and example["role"] == detected_role:
            score += 5
        
        # Technology/skill overlap
        example_tech_lower = [t.lower() for t in example["technologies"]]
        tech_matches = sum(
            1 for skill in skills_lower
            if any(skill in tech or tech in skill for tech in example_tech_lower)
        )
        score += tech_matches * 2
        
        # Keywords in resume text matching example technologies
        text_tech_matches = sum(
            1 for tech in example_tech_lower
            if tech in resume_lower
        )
        score += text_tech_matches
        
        if score > 0:
            scored_examples.append((score, example))
    
    # Sort by score (descending) and return top examples
    scored_examples.sort(key=lambda x: x[0], reverse=True)
    
    # Extract just the bullet text from top matches
    top_bullets = [example["bullet"] for score, example in scored_examples[:limit]]
    
    logger.info(
        "Retrieved %d relevant examples (detected role: %s, skills: %s)",
        len(top_bullets),
        detected_role or "unknown",
        ", ".join(detected_skills[:5])
    )
    
    return top_bullets


async def _ollama_generate(payload: Dict[str, Any], purpose: str) -> Optional[Dict[str, Any]]:
    if not settings.ollama_url:
        return None

    base_url = str(settings.ollama_url).rstrip("/")
    timeout = httpx.Timeout(90.0, connect=10.0, read=90.0)
    max_attempts = 3
    last_error: Optional[Exception] = None

    for attempt in range(1, max_attempts + 1):
        try:
            async with httpx.AsyncClient(timeout=timeout) as client:
                response = await client.post(f"{base_url}/api/generate", json=payload)
                response.raise_for_status()
                data = response.json()
        except httpx.TimeoutException as exc:
            last_error = exc
            logger.warning("%s model timed out (attempt %s/%s)", purpose, attempt, max_attempts)
        except Exception as exc:  # pragma: no cover - defensive network guard
            last_error = exc
            logger.warning(
                "%s model failed (attempt %s/%s, %s): %s",
                purpose,
                attempt,
                max_attempts,
                exc.__class__.__name__,
                exc,
            )
        else:
            raw = data.get("response") if isinstance(data, dict) else None
            if not raw and isinstance(data, dict):
                raw = data.get("message")
            if isinstance(raw, dict):
                raw = raw.get("content")
            if isinstance(raw, str):
                raw = raw.strip()
            if not raw or not isinstance(raw, str):
                logger.warning("%s model returned empty payload", purpose)
                return None
            try:
                parsed = json.loads(raw)
            except json.JSONDecodeError:
                start = raw.find("{")
                end = raw.rfind("}")
                parsed = None
                if start != -1 and end != -1 and start < end:
                    try:
                        parsed = json.loads(raw[start : end + 1])
                    except Exception:
                        parsed = None
                if not isinstance(parsed, dict):
                    logger.warning("%s model response was not valid JSON: %s", purpose, raw[:200])
                    return None
            else:
                if not isinstance(parsed, dict):
                    logger.warning("%s model JSON payload was unexpected type: %s", purpose, type(parsed).__name__)
                    return None
            return parsed

        if attempt < max_attempts:
            await asyncio.sleep(float(attempt))

    if last_error:
        logger.warning(
            "%s model exhausted retries (%s attempts, %s): %s",
            purpose,
            max_attempts,
            last_error.__class__.__name__ if last_error else "unknown",
            last_error,
        )
    return None


async def _call_resume_model(text: str, detected_skills: Sequence[str]) -> Optional[Dict[str, Any]]:
    if not settings.resume_review_model:
        return None

    resume_excerpt = _trim_for_model(text)
    skills_line = ", ".join(detected_skills) if detected_skills else "none detected"

    system_prompt = (
        "You are a senior career advisor and ATS expert with 15+ years of experience reviewing resumes across industries. "
        "You understand what hiring managers and recruiters look for, how ATS systems parse resumes, and modern best practices. "
        "Provide actionable, specific, and professional feedback. Respond with strict JSON only, no commentary outside the JSON structure."
    )

    user_prompt = textwrap.dedent(
        f"""
        Conduct a comprehensive resume analysis and provide professional feedback in JSON format with these keys:

        - summary (string): Your honest, candid opinion about this resume in 2-4 sentences. Be direct and truthful - if it's weak, say so. If it's strong, explain why. Address what story this resume tells, how competitive it is in today's job market, and your gut reaction as someone who has reviewed thousands of resumes. Be constructive but don't sugarcoat.
        
        - improvementTips (array of 5-8 specific, actionable strings): Concrete recommendations to strengthen this resume. Focus on:
          * Quantifiable achievements (add metrics, percentages, dollar amounts)
          * Action verbs and impact statements
          * Technical skills and certifications to add
          * Formatting and ATS optimization
          * Content gaps or weak areas that need expansion
          Example: "Add metrics to your project descriptions (e.g., 'Reduced load time by 40%' instead of 'Improved performance')"
        
        - organizationAdvice (array of 3-5 strings): Structural improvements for better readability and ATS compatibility:
          * Section ordering and hierarchy
          * Length and conciseness recommendations
          * Formatting consistency
          * Header and contact information placement
        
        - riskFlags (array of 0-4 strings): Critical issues that could hurt the candidate's chances:
          * Employment gaps without explanation
          * Typos, grammatical errors, or unprofessional language
          * Missing crucial information (dates, locations, etc.)
          * Over-used buzzwords without substance
          * Irrelevant or outdated information
        
        - strengthHighlights (array of 4-6 strings): The resume's strongest selling points:
          * Most impressive accomplishments with quantifiable impact
          * Rare or highly valued skills
          * Notable companies, projects, or recognitions
          * Clear career progression or specialization
        
        - skillGaps (array of 3-5 strings): Important skills or experiences commonly expected in this field that are missing or under-represented
        
        - marketAlignment (string): 2-3 sentences on how well this resume aligns with current market demands, industry trends, and what roles they're best positioned for

        Detected technical skills: {skills_line}
        
        Be specific, cite examples from the resume when giving feedback, and ensure all advice is immediately actionable.

        Resume text:
        ---
        {resume_excerpt}
        ---
        """
    ).strip()

    payload = {
        "model": settings.resume_review_model,
        "system": system_prompt,
        "prompt": user_prompt,
        "stream": False,
        "format": "json",
    }

    return await _ollama_generate(payload, "resume analysis")


async def _call_resume_rewrite_model(
    text: str,
    detected_skills: Sequence[str],
    context: Dict[str, Any],
) -> Optional[Dict[str, Any]]:
    if not settings.resume_review_model:
        return None

    resume_excerpt = _trim_for_model(text, limit=6500)
    style_label = context.get("style_label") or context.get("style") or "Global Modern"
    style_prompt = context.get("style_prompt") or ""
    highlights = context.get("highlights") or []
    missing_sections = context.get("missing_sections") or []
    sections_block = context.get("sections_block") or ""
    detected_line = ", ".join(detected_skills) if detected_skills else "none"

    # RAG: Retrieve relevant example bullets (reduced to 5 for performance)
    relevant_examples = _retrieve_relevant_examples(text, detected_skills, limit=5)
    examples_text = ""
    if relevant_examples:
        numbered_examples = "\n".join(f"{i+1}. {ex}" for i, ex in enumerate(relevant_examples))
        examples_text = f"""
        
STUDY THESE {len(relevant_examples)} EXAMPLES (match this quality):
{numbered_examples}
"""

    helper_notes: List[str] = []
    if style_prompt:
        helper_notes.append(f"Style guidance: {style_prompt}")
    if sections_block:
        helper_notes.append(f"Section status: {sections_block}")
    if highlights:
        helper_notes.append("Positive highlights: " + "; ".join(highlights[:6]))
    if missing_sections:
        helper_notes.append("Missing sections that may need synthesis: " + ", ".join(missing_sections[:4]))

    context_block = "\n".join(helper_notes)

    system_prompt = (
        "You are a professional resume writer and ATS optimization specialist. "
        "Transform resumes into polished, achievement-focused documents that pass ATS systems and impress hiring managers. "
        "CRITICAL: Use ONLY past-tense action verbs (Architected, Built, Led, Implemented, Optimized). "
        "NEVER use gerunds (architecting, building, leading). NEVER use incomplete sentences or fragments. "
        "Every bullet MUST be a complete sentence starting with a strong verb and including specific metrics. "
        "Output must be valid JSON with a 'document' object. Never include markdown, commentary, or explanations outside the JSON structure."
    )

    user_prompt = textwrap.dedent(
        f"""
        Transform this resume into a compelling, ATS-optimized document using the "{style_label}" style.
        
        Core technical skills detected: {detected_line}
        {context_block}
        {examples_text}

        CRITICAL RULES - EVERY BULLET MUST:
        1. Start with past-tense ACTION VERB (Built, Architected, Led, Optimized) - NO -ing words (building, boosting)
        2. Be COMPLETE sentence: verb + what + technology + quantified result
        3. Include METRICS: %, $, users, time, scale (e.g., "500K requests/day", "$1.4M revenue", "35M users")
        4. Mention SPECIFIC TECH: React, Node.js, PostgreSQL, AWS, Docker, etc.
        5. Max 5 bullets per role - prioritize by impact

        EXEMPLARY BULLET PATTERNS (replicate this quality):
        
        Backend/Infrastructure:
        - "Architected microservices infrastructure using Docker, Kubernetes, and Istio, scaling from 100K to 5M daily active users while reducing infrastructure costs by 35%"
        - "Implemented distributed caching layer with Redis Cluster handling 2M requests/second, decreasing API response time by 70% and eliminating 99% of database bottlenecks"
        
        Frontend/Full-Stack:
        - "Led migration from monolithic application to React-based SPA with Next.js, improving page load speed by 60% and increasing user engagement by 45%"
        - "Built real-time analytics dashboard using React, D3.js, and WebSocket, processing 100K events/minute for 500+ enterprise clients"
        
        Leadership/Impact:
        - "Spearheaded cross-functional team of 12 engineers to deliver enterprise SaaS platform 3 weeks ahead of schedule, generating $2.8M in first-year revenue"
        - "Established CI/CD pipeline using Jenkins and GitHub Actions, reducing deployment time from 4 hours to 12 minutes and increasing release frequency by 300%"

        Output strict JSON with this exact structure:
        {{
          "full_name": "string (preserve original name EXACTLY as written)",
          
          "headline": "string (professional title + key expertise, 6-10 words max, e.g., 'Senior Software Engineer | Cloud Architecture & DevOps' or 'Full-Stack Developer | React, Node.js, AWS')",
          
          "summary": "string (3-4 impactful sentences following this pattern:
            Sentence 1: Role + years of experience + core expertise
            Sentence 2: Most impressive quantified achievement or specialization  
            Sentence 3: Technical skills and what problems you solve
            Sentence 4: Career goal or what you bring to organizations
            Example: 'Full-Stack Software Engineer with 5+ years building scalable web applications for high-traffic platforms. Led development of microservices architecture serving 5M users, reducing infrastructure costs by 40%. Expert in React, Node.js, PostgreSQL, and AWS with proven ability to deliver mission-critical systems on aggressive timelines. Seeking senior engineering role where I can architect solutions that drive business growth and technical innovation.')",
          
          "core_skills": ["8-12 technical skills, tools, and frameworks as concise strings. Prioritize: programming languages, frameworks, databases, cloud platforms, methodologies. Example: 'React & Redux', 'Node.js & Express', 'PostgreSQL & MongoDB', 'AWS (EC2, S3, Lambda)', 'Docker & Kubernetes', 'CI/CD (Jenkins, GitHub Actions)', 'RESTful API Design', 'Microservices Architecture', 'Agile/Scrum', 'TypeScript'"],
          
          "experience": [
            {{
              "role": "string (exact job title from original)",
              "company": "string (exact company name from original)",
              "location": "string (city, state/country or 'Remote' - preserve original if available)",
              "dates": "string (format as 'Month YYYY - Month YYYY' or 'Month YYYY - Present', e.g., 'Jan 2020 - Present')",
              "bullets": ["3-5 bullets following ALL rules above. Each MUST:
                - Start with strong past-tense action verb (or present for current role)
                - Include specific technologies/tools used
                - Contain quantified metrics/impact
                - Be complete, standalone sentences
                - Follow ACTION + WHAT + HOW + RESULT formula
                - Be ordered by impact (most impressive first)"]
            }}
          ],
          
          "projects": [
            {{
              "title": "string (use 'Key Projects' or 'Notable Projects' as section title)",
              "items": ["2-4 project descriptions, each following pattern: 'Project name - Brief description with technologies used and measurable outcome. Example: 'E-commerce Platform - Built full-stack marketplace using React, Node.js, and Stripe API, processing $500K in transactions within first 3 months with 99.9% uptime'"]
            }}
          ],
          
          "education": [
            {{
              "title": "string (format: 'Degree, Major - Institution', e.g., 'Bachelor of Science, Computer Science - Massachusetts Institute of Technology')",
              "items": ["Optional array of distinctions like 'GPA: 3.8/4.0', 'Summa Cum Laude', 'Dean's List', 'Relevant Coursework: Machine Learning, Distributed Systems' - use empty array if none applicable"]
            }}
          ],
          
          "extras": [
            {{
              "title": "string (section name: 'Certifications', 'Awards & Recognition', 'Publications', 'Open Source', 'Speaking')",
              "items": ["Relevant items with dates/context. Example: 'AWS Certified Solutions Architect - Professional (2023)', 'Best Paper Award - IEEE Conference on Cloud Computing (2022)'"]
            }}
          ]
        }}

        Original resume text:
        ---
        {resume_excerpt}
        ---
        
        Output ONLY valid JSON. NO -ing words. NO fragments. ALL bullets complete with tech + metrics.
        """
    ).strip()

    payload = {
        "model": settings.resume_review_model,
        "system": system_prompt,
        "prompt": user_prompt,
        "stream": False,
        "format": "json",
    }

    return await _ollama_generate(payload, "resume rewrite")


async def _build_document_from_model(
    text: str,
    detected_skills: Sequence[str],
    context: Dict[str, Any],
) -> Optional[EnhancedResumeDocument]:
    ai_payload = await _call_resume_rewrite_model(text, detected_skills, context)
    if not ai_payload:
        return None

    candidates: List[Dict[str, Any]] = []
    if isinstance(ai_payload, dict):
        candidates.append(ai_payload)
        document_body = ai_payload.get("document") if isinstance(ai_payload.get("document"), dict) else None
        if document_body:
            candidates.append(document_body)

    for candidate in candidates:
        # Post-process: Clean experience bullets before validation
        if isinstance(candidate.get('experience'), list):
            candidate['experience'] = _clean_experience_bullets(candidate['experience'])
        
        prepared = _prepare_enhanced_payload(candidate)
        
        # Clean again after preparation
        if isinstance(prepared.get('experience'), list):
            prepared['experience'] = _clean_experience_bullets(prepared['experience'])
        
        try:
            document = EnhancedResumeDocument.model_validate(prepared)
            logger.info("✅ Resume document validated successfully with %d experience entries", len(document.experience))
            return document
        except ValidationError as exc:
            logger.debug("Resume document validation failed: %s", exc)
            continue

    return None


def _fallback_enhanced_document(
    text: str,
    detected_skills: Sequence[str],
    missing_skills: Sequence[str],
) -> EnhancedResumeDocument:
    highlights = _extract_positive_highlights(text, detected_skills)[:5]
    tips = generate_improvement_tips(missing_skills, text)[:6]
    intro = rewrite_summary(text, detected_skills)

    bullets = highlights or tips or [
        "Demonstrate leadership and measurable outcomes for each role to increase impact."
    ]

    extras: List[EnhancedResumeListSection] = []
    if tips:
        extras.append(
            EnhancedResumeListSection(
                title="Recommended Improvements",
                items=tips,
            )
        )

    return EnhancedResumeDocument(
        summary=intro,
        core_skills=list(detected_skills)[:10],
        experience=[
            EnhancedResumeExperience(
                role="Recent Highlights",
                bullets=bullets,
            )
        ],
        extras=extras,
    )


def _truncate_words(text: str, max_words: int) -> str:
    words = text.split()
    if len(words) <= max_words:
        return text
    return " ".join(words[:max_words]) + "…"


def _clean_bullet_text(text: str, max_words: int = 28) -> Optional[str]:
    cleaned = " ".join(text.replace("•", " ").replace("-  ", " ").split())
    if not cleaned:
        return None
    return _truncate_words(cleaned, max_words)


def _trim_bullets(items: Sequence[str], limit: int = 5) -> List[str]:
    trimmed: List[str] = []
    for raw in items:
        cleaned = _clean_bullet_text(str(raw))
        if not cleaned:
            continue
        if cleaned in trimmed:
            continue
        trimmed.append(cleaned)
        if len(trimmed) >= limit:
            break
    return trimmed


def _append_extra_section(
    sections: List[EnhancedResumeListSection],
    title: str,
    items: Sequence[str],
) -> List[EnhancedResumeListSection]:
    valid_items = [item for item in _trim_bullets(items, limit=6) if item]
    if not valid_items:
        return sections
    for section in sections:
        if section.title.lower() == title.lower():
            existing = _merge_unique(section.items, valid_items, limit=8)
            section.items = existing
            return sections
    sections.append(EnhancedResumeListSection(title=title, items=valid_items))
    return sections


def _post_process_enhanced_document(
    document: EnhancedResumeDocument,
    detected_skills: Sequence[str],
    highlights: Sequence[str],
    improvement_tips: Sequence[str],
    context: Dict[str, Any],
) -> EnhancedResumeDocument:
    summary_snippet = context.get("summary_snippet") or ""
    if document.summary:
        document.summary = _truncate_words(document.summary.strip(), 60)
    else:
        document.summary = summary_snippet or rewrite_summary(" ".join(highlights), detected_skills)

    if not document.core_skills:
        document.core_skills = list(detected_skills)[:10]
    else:
        document.core_skills = _merge_unique([], document.core_skills, limit=12)

    normalized_highlights = [item for item in _trim_bullets(highlights, limit=6) if item]
    original_bullets = [item for item in _trim_bullets(context.get("original_bullets", []), limit=8) if item]
    roles = context.get("roles") or []

    if not document.experience:
        document.experience = [
            EnhancedResumeExperience(
                role="Key Achievements",
                bullets=normalized_highlights
                or original_bullets[:4]
                or _trim_bullets(improvement_tips, limit=3),
            )
        ]

    for entry in document.experience:
        entry.role = entry.role or "Experience Highlight"
        entry.bullets = _trim_bullets(entry.bullets)
        if not entry.bullets and normalized_highlights:
            entry.bullets = [normalized_highlights.pop(0)]
        if not entry.bullets and original_bullets:
            entry.bullets = [original_bullets.pop(0)]
        entry.bullets = entry.bullets[:5]

    if normalized_highlights:
        document.experience[0].bullets = _trim_bullets(
            [*document.experience[0].bullets, *normalized_highlights],
            limit=5,
        )

    if original_bullets:
        document.experience[0].bullets = _trim_bullets(
            [*document.experience[0].bullets, *original_bullets],
            limit=5,
        )

    if roles and document.experience:
        document.experience[0].role = document.experience[0].role or roles[0]

    document.projects = [
        EnhancedResumeListSection(title=section.title, items=_trim_bullets(section.items, limit=4))
        for section in document.projects
    ]
    document.education = [
        EnhancedResumeListSection(title=section.title, items=_trim_bullets(section.items, limit=4))
        for section in document.education
    ]
    document.extras = [
        EnhancedResumeListSection(title=section.title, items=_trim_bullets(section.items, limit=6))
        for section in document.extras
    ]

    if improvement_tips:
        document.extras = _append_extra_section(
            list(document.extras),
            "Recommended Next Steps",
            improvement_tips,
        )

    return document


async def _build_enhanced_resume_document_internal(
    text: str,
    style: str,
) -> Tuple[EnhancedResumeDocument, Dict[str, Any], Sequence[str], Sequence[str]]:
    detected, missing = detect_skills(text)
    detected = _rank_detected_skills(text, detected)[:12]

    context = _compose_resume_context(text, detected, style)
    document = await _build_document_from_model(text, detected, context)
    if document is None:
        document = _fallback_enhanced_document(text, detected, missing)

    if not document.summary:
        document.summary = rewrite_summary(text, detected)
    if not document.core_skills:
        document.core_skills = list(detected)[:10]

    if not document.experience:
        highlights = _extract_positive_highlights(text, detected)
        document.experience = [
            EnhancedResumeExperience(
                role="Recent Highlights",
                bullets=highlights[:5],
            )
        ]

    tips = generate_improvement_tips(missing, text)
    highlights = _extract_positive_highlights(text, detected)
    document = _post_process_enhanced_document(document, detected, highlights, tips, context)
    return document, context, detected, missing


async def build_enhanced_resume_document(text: str, style: str = "global") -> EnhancedResumeDocument:
    document, _, _, _ = await _build_enhanced_resume_document_internal(text, style)
    return document


def _summarize_resume_changes(
    document: EnhancedResumeDocument,
    context: Dict[str, Any],
    detected_skills: Sequence[str],
    style_label: str,
) -> Tuple[str, List[ResumeRewriteChange]]:
    changes: List[ResumeRewriteChange] = []

    summary_before = (context.get("summary_snippet") or "").strip()
    summary_after = (document.summary or "").strip()
    if summary_after:
        before_snippet = _truncate_words(summary_before, 36) if summary_before else None
        after_snippet = _truncate_words(summary_after, 36)
        if before_snippet != after_snippet:
            changes.append(
                ResumeRewriteChange(
                    section="Summary",
                    before=before_snippet,
                    after=after_snippet,
                    reasoning=(
                        f"Sharpened the summary to foreground quantifiable impact while matching the {style_label} tone."
                    ),
                )
            )

    original_top_skills = [skill for skill in detected_skills][:10]
    new_core_skills = [skill for skill in document.core_skills if skill]
    if new_core_skills:
        added = [skill for skill in new_core_skills if skill not in original_top_skills][:4]
        removed = [skill for skill in original_top_skills if skill not in new_core_skills][:3]
        if added or removed or new_core_skills != original_top_skills:
            reasoning_bits: List[str] = []
            if added:
                reasoning_bits.append("surfaced region-relevant keywords like " + ", ".join(added))
            if removed:
                reasoning_bits.append("de-emphasized lower-signal terms such as " + ", ".join(removed))
            if not reasoning_bits:
                reasoning_bits.append("re-ordered strengths by market demand")
            changes.append(
                ResumeRewriteChange(
                    section="Core Skills",
                    before=", ".join(original_top_skills) or None,
                    after=", ".join(new_core_skills),
                    reasoning="; ".join(reasoning_bits) + ".",
                )
            )

    original_bullets = context.get("original_bullets") or []
    new_bullet_count = sum(len(entry.bullets) for entry in document.experience)
    if new_bullet_count and (new_bullet_count != len(original_bullets) or not original_bullets):
        before_text = (
            f"{len(original_bullets)} bullet lines detected" if original_bullets else "Narrative format without bullets"
        )
        after_text = f"{new_bullet_count} bullet lines optimized across roles"
        changes.append(
            ResumeRewriteChange(
                section="Experience",
                before=before_text,
                after=after_text,
                reasoning="Standardized each role to concise, impact-first bullets capped at five per position.",
            )
        )

    missing_sections = {item.lower() for item in context.get("missing_sections", [])}
    if document.projects and "projects" in missing_sections:
        changes.append(
            ResumeRewriteChange(
                section="Projects",
                before="Projects section missing in source",
                after="Added curated project highlights",
                reasoning="Highlighted portfolio projects to close the gap flagged during analysis.",
            )
        )
    if document.education and "education" in missing_sections:
        changes.append(
            ResumeRewriteChange(
                section="Education",
                before="Education section missing in source",
                after="Added structured education block",
                reasoning="Restored education details so recruiters can verify credentials quickly.",
            )
        )
    if document.extras and "additional" in missing_sections:
        changes.append(
            ResumeRewriteChange(
                section="Additional Highlights",
                before="Additional highlights missing in source",
                after="Surfaced supporting achievements",
                reasoning="Captured certifications, awards, or volunteer impact that were previously buried.",
            )
        )

    had_metrics = bool(context.get("metrics_present"))
    has_metrics_now = _document_has_metrics(document)
    if has_metrics_now and not had_metrics:
        changes.append(
            ResumeRewriteChange(
                section="Impact Metrics",
                before="Few measurable outcomes detected",
                after="Multiple bullets now reference KPIs, revenue, or growth",
                reasoning="Wove hard numbers into accomplishments to strengthen credibility.",
            )
        )

    extras_added = 1 if document.extras else 0
    change_summary = (
        f"Crafted a {style_label} layout with {len(document.experience)} experience entries, "
        f"{len(new_core_skills)} core skills, {len(document.projects)} project highlights, "
        f"and {len(document.education)} education blocks."
    )
    if extras_added:
        change_summary += " Additional highlights were surfaced for extra context."

    return change_summary, changes


async def build_resume_design_preview(text: str, style: str = "global") -> ResumeDesignPreview:
    document, context, detected, _ = await _build_enhanced_resume_document_internal(text, style)

    style_key, preset, theme = _resolve_theme(style)
    style_label = preset.get("label", style_key.title())

    html = _render_resume_html(document, style_key, style_label, theme)
    css = _build_resume_css(theme)
    change_summary, changes = _summarize_resume_changes(document, context, detected, style_label)

    return ResumeDesignPreview(
        html=html,
        css=css,
        style_key=style_key,
        style_label=style_label,
        change_summary=change_summary,
        changes=changes,
    )


def _extract_bullet_lines(text: str, max_items: int = 20) -> List[str]:
    bullets: List[str] = []
    for raw_line in text.splitlines():
        stripped = raw_line.strip()
        if len(stripped) < 4:
            continue
        if stripped.startswith(("-", "•", "*")):
            candidate = stripped.lstrip("-•* ")
            if candidate:
                bullets.append(candidate)
        elif re.match(r"^[A-Za-z].*\d", stripped) and len(stripped.split()) <= 18:
            bullets.append(stripped)
        if len(bullets) >= max_items:
            break
    return bullets


def _extract_roles(text: str, max_items: int = 8) -> List[str]:
    roles: List[str] = []
    keywords = {"engineer", "developer", "manager", "lead", "director", "analyst", "scientist", "architect"}
    for raw_line in text.splitlines():
        stripped = raw_line.strip()
        if not stripped or stripped.startswith(("-", "•", "*")):
            continue
        lower = stripped.lower()
        if any(keyword in lower for keyword in keywords) and 2 <= len(stripped.split()) <= 12:
            roles.append(stripped)
        if len(roles) >= max_items:
            break
    return roles


def _resolve_resume_style(style: str) -> Dict[str, Any]:
    style_key = style.lower().strip() if style else "global"
    return RESUME_STYLE_PRESETS.get(style_key, RESUME_STYLE_PRESETS["global"])


def _compose_resume_context(
    text: str,
    detected_skills: Sequence[str],
    style: str,
) -> Dict[str, Any]:
    normalized = " ".join(text.split())
    summary_snippet = textwrap.shorten(normalized, width=420, placeholder="…") if normalized else ""
    present_sections, missing_sections = _extract_sections(text)
    highlights = _extract_positive_highlights(text, detected_skills)[:8]
    original_bullets = _extract_bullet_lines(text, max_items=18)
    roles = _extract_roles(text)
    style_info = _resolve_resume_style(style)
    sections_parts: List[str] = []
    if present_sections:
        sections_parts.append("present: " + ", ".join(present_sections[:6]))
    if missing_sections:
        sections_parts.append("missing: " + ", ".join(missing_sections[:4]))
    if not sections_parts:
        sections_parts.append("structure unclear")

    sections_block = " | ".join(sections_parts)
    return {
        "summary_snippet": summary_snippet,
        "sections": present_sections,
        "sections_block": sections_block,
        "highlights": highlights,
        "missing_sections": missing_sections,
        "metrics_present": _has_metrics(text),
        "original_bullets": original_bullets,
        "roles": roles,
        "style": style,
        "style_prompt": style_info.get("prompt", ""),
        "style_label": style_info.get("label", style.title()),
        "style_regions": style_info.get("regions", []),
    }


def _resolve_theme(style: str) -> Tuple[str, Dict[str, Any], Dict[str, str]]:
    style_key = style.lower().strip() if style else "global"
    if style_key not in RESUME_STYLE_PRESETS:
        style_key = "global"
    preset = RESUME_STYLE_PRESETS[style_key]
    theme = RESUME_STYLE_THEMES.get(style_key, RESUME_STYLE_THEMES["global"])
    return style_key, preset, theme


def _document_has_metrics(document: EnhancedResumeDocument) -> bool:
    pattern = re.compile(r"\d")
    for entry in document.experience:
        for bullet in entry.bullets:
            if bullet and pattern.search(bullet):
                return True
    collections: Sequence[EnhancedResumeListSection] = (
        list(document.projects) + list(document.education) + list(document.extras)
    )
    for section in collections:
        for item in section.items:
            if item and pattern.search(item):
                return True
    return False


def _collect_section_names(document: EnhancedResumeDocument) -> List[str]:
    names: List[str] = []
    if document.summary:
        names.append("Summary")
    if document.experience:
        names.append("Experience")
    if document.projects:
        names.append("Projects")
    if document.education:
        names.append("Education")
    if document.extras:
        names.append("Additional Highlights")
    return names


def _build_resume_css(theme: Dict[str, str]) -> str:
    accent = theme.get("accent", "#2563eb")
    accent_soft = theme.get("accent_soft", "#dbeafe")
    text_main = theme.get("text_main", "#0f172a")
    text_muted = theme.get("text_muted", "#475569")
    bg_panel = theme.get("bg_panel", "#ffffff")

    return textwrap.dedent(
        """
        @page {{
            size: Letter;
            margin: 0.6in 0.7in;
        }}

        * {{
            box-sizing: border-box;
        }}

        body {{
            font-family: 'Helvetica Neue', Arial, sans-serif;
            color: {text_main};
            background: #ffffff;
            font-size: 10.5pt;
            line-height: 1.5;
            margin: 0;
            padding: 0;
        }}

        .resume {{
            background: {bg_panel};
            max-width: 100%;
            width: 100%;
            overflow: hidden;
        }}

        .resume__header {{
            background: {accent};
            color: #ffffff;
            padding: 20px 22px;
            margin-bottom: 20px;
            border-bottom: 3px solid {accent};
            page-break-after: avoid;
        }}

        .resume__title {{
            font-size: 22pt;
            font-weight: 700;
            margin: 0 0 6px 0;
            word-wrap: break-word;
        }}

        .resume__headline {{
            color: rgba(255, 255, 255, 0.95);
            margin: 0;
            font-size: 10.5pt;
            font-weight: 400;
        }}

        .resume__style-tag {{
            display: none;
        }}

        .resume__columns {{
            display: table;
            width: 100%;
            table-layout: fixed;
        }}

        .resume__main {{
            display: table-cell;
            width: 65%;
            padding-right: 20px;
            vertical-align: top;
        }}

        .resume__aside {{
            display: table-cell;
            width: 35%;
            padding-left: 20px;
            border-left: 2px solid #e2e8f0;
            vertical-align: top;
        }}

        .resume__section {{
            margin-bottom: 20px;
            page-break-inside: avoid;
        }}

        .resume__section-title {{
            font-size: 11.5pt;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.05em;
            color: {accent};
            margin: 0 0 10px 0;
            padding-bottom: 5px;
            border-bottom: 2px solid {accent};
            page-break-after: avoid;
        }}

        .resume__section-title::after {{
            display: none;
        }}

        .resume__section p {{
            margin: 0 0 10px 0;
            color: {text_muted};
            word-wrap: break-word;
            overflow-wrap: break-word;
        }}

        .resume__list {{
            margin: 10px 0 0 0;
            padding: 0;
            list-style-type: none;
        }}

        .resume__list-item {{
            position: relative;
            padding-left: 20px;
            margin-bottom: 8px;
            color: {text_main};
            font-weight: 400;
            font-size: 10pt;
            line-height: 1.5;
            counter-increment: resume-item;
            word-wrap: break-word;
            overflow-wrap: break-word;
            page-break-inside: avoid;
        }}

        .resume__list-item::before {{
            content: counter(resume-item) ". ";
            position: absolute;
            left: 0;
            top: 0;
            color: {accent};
            font-size: 9.5pt;
            font-weight: 700;
        }}

        .timeline__item .resume__list {{
            counter-reset: resume-item;
        }}

        .chip-list {{
            margin: 10px 0;
        }}

        .chip {{
            display: inline-block;
            background: {accent};
            color: #ffffff;
            padding: 4px 11px;
            margin: 0 7px 7px 0;
            font-size: 8.5pt;
            font-weight: 600;
            border-radius: 3px;
        }}

        .timeline__item {{
            border-left: 2px solid {accent};
            padding-left: 14px;
            margin-left: 4px;
            margin-bottom: 18px;
            position: relative;
            page-break-inside: avoid;
        }}

        .timeline__item::before {{
            content: '';
            position: absolute;
            left: -5px;
            top: 4px;
            width: 8px;
            height: 8px;
            border-radius: 50%;
            background: {accent};
        }}

        .timeline__role {{
            font-weight: 700;
            margin: 0 0 3px 0;
            font-size: 11pt;
            color: {text_main};
            word-wrap: break-word;
        }}

        .timeline__meta {{
            color: {text_muted};
            font-size: 9pt;
            margin: 0 0 8px 0;
            font-weight: 400;
        }}

        .section__subtitle {{
            font-weight: 600;
            margin: 0 0 6px 0;
            font-size: 10pt;
        }}

        .muted {{
            color: {text_muted};
        }}

        .resume__summary {{
            background: #f1f5f9;
            border-left: 4px solid {accent};
            padding: 14px 16px;
            margin-bottom: 20px;
            page-break-inside: avoid;
        }}

        .resume__summary p {{
            margin: 0;
            font-size: 10pt;
            color: {text_main};
            font-weight: 400;
            line-height: 1.6;
            word-wrap: break-word;
            overflow-wrap: break-word;
        }}

        .resume__aside .resume__section {{
            background: #f8fafc;
            padding: 12px 14px;
        }}

        /* Ensure no page breaks in critical areas */
        h1, h2, h3, h4, h5, h6 {{
            page-break-after: avoid;
        }}

        /* Handle long words */
        p, li, span, div {{
            word-wrap: break-word;
            overflow-wrap: break-word;
            hyphens: auto;
        }}
        """.format(
            accent=accent,
            accent_soft=accent_soft,
            text_main=text_main,
            text_muted=text_muted,
            bg_panel=bg_panel,
        )
    )




def _render_inline_resume_html(
    document: EnhancedResumeDocument,
    style_label: str,
    theme: Dict[str, str],
) -> str:
    accent = theme.get("accent", "#2563eb")

    def esc(value: Optional[str]) -> str:
        return html_utils.escape(value) if value else ""

    def render_list(items: Sequence[str]) -> str:
        parts = [f"<div class=\"resume__list-item\">{esc(item)}</div>" for item in items if item]
        if not parts:
            return ""
        return "<div class=\"resume__list\">" + "".join(parts) + "</div>"

    experience_html = []
    for entry in document.experience:
        bullets_html = render_list(entry.bullets)
        meta_parts = [esc(entry.company), esc(entry.location), esc(entry.dates)]
        meta = " | ".join(part for part in meta_parts if part)
        experience_html.append(
            """
            <article class=\"timeline__item\">
                <p class=\"timeline__role\">{role}</p>
                {meta_block}
                {bullets}
            </article>
            """.format(
                role=esc(entry.role or "Experience"),
                meta_block=f"<p class=\"timeline__meta\">{meta}</p>" if meta else "",
                bullets=bullets_html or "",
            )
        )

    def render_section_collection(sections: Sequence[EnhancedResumeListSection]) -> str:
        rendered: List[str] = []
        for section in sections:
            items_html = render_list(section.items)
            if not items_html:
                continue
            title_html = f"<p class=\"section__subtitle\">{esc(section.title)}</p>" if section.title else ""
            rendered.append(f"<div class=\"resume__section\">{title_html}{items_html}</div>")
        return "".join(rendered)

    core_skills = "".join(f"<span class=\"chip\">{esc(skill)}</span>" for skill in document.core_skills if skill)

    return textwrap.dedent(
        f"""
        <!DOCTYPE html>
        <html lang=\"en\">
        <head>
            <meta charset=\"utf-8\" />
            <title>Enhanced Resume</title>
            <style>{_build_resume_css(theme)}</style>
        </head>
        <body>
            <div class=\"resume\">
                <header class=\"resume__header\">
                    <div>
                        <h1 class=\"resume__title\">{esc(document.full_name or 'Enhanced Resume')}</h1>
                        <p class=\"resume__headline\">{esc(document.headline or '')}</p>
                    </div>
                    <div class=\"resume__style-tag\">{esc(style_label)}</div>
                </header>

                <section class=\"resume__section resume__summary\">
                    <h2 class=\"resume__section-title\">Summary</h2>
                    <p>{esc(document.summary)}</p>
                </section>

                <div class=\"resume__columns\">
                    <main class=\"resume__main\">
                        <section class=\"resume__section\">
                            <h2 class=\"resume__section-title\">Experience</h2>
                            {''.join(experience_html)}
                        </section>
                        <section class=\"resume__section\">
                            <h2 class=\"resume__section-title\">Projects</h2>
                            {render_section_collection(document.projects)}
                        </section>
                    </main>
                    <aside class=\"resume__aside\">
                        <section class=\"resume__section\">
                            <h2 class=\"resume__section-title\">Core Skills</h2>
                            <div class=\"chip-list\">{core_skills}</div>
                        </section>
                        <section class=\"resume__section\">
                            <h2 class=\"resume__section-title\">Education</h2>
                            {render_section_collection(document.education)}
                        </section>
                        <section class=\"resume__section\">
                            <h2 class=\"resume__section-title\">Additional</h2>
                            {render_section_collection(document.extras)}
                        </section>
                    </aside>
                </div>
            </div>
        </body>
        </html>
        """
    )


def _render_resume_html(
    document: EnhancedResumeDocument,
    style_key: str,
    style_label: str,
    theme: Dict[str, str],
) -> str:
    context = {
        "document": document,
        "theme": theme,
        "style_key": style_key,
        "style_label": style_label,
    }
    try:
        template = TEMPLATE_ENV.get_template(DEFAULT_RESUME_TEMPLATE)
    except TemplateNotFound:
        logger.warning("Resume template %s not found; using inline fallback.", DEFAULT_RESUME_TEMPLATE)
        return _render_inline_resume_html(document, style_label, theme)
    except Exception as exc:  # pragma: no cover - defensive guard
        logger.warning("Loading resume template failed: %s", exc)
        return _render_inline_resume_html(document, style_label, theme)

    try:
        return template.render(**context)
    except Exception as exc:  # pragma: no cover - template rendering guard
        logger.warning("Rendering resume template failed: %s", exc)
        return _render_inline_resume_html(document, style_label, theme)


def _escape_pdf_text(value: str) -> str:
    return value.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")


def _simple_pdf_from_lines(lines: Sequence[str]) -> bytes:
    buffer = io.BytesIO()
    buffer.write(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n")

    offsets: List[int] = []

    def write_object(payload: bytes) -> None:
        offsets.append(buffer.tell())
        obj_number = len(offsets)
        buffer.write(f"{obj_number} 0 obj\n".encode("ascii"))
        buffer.write(payload)
        buffer.write(b"\nendobj\n")

    text_commands = [
        "BT",
        "/F1 11 Tf",
        "72 760 Td",
        "14 TL",
    ]
    for raw_line in lines or ["Enhanced resume preview"]:
        safe_line = _escape_pdf_text(raw_line)
        text_commands.append(f"({safe_line}) Tj")
        text_commands.append("T*")
    text_commands.append("ET")
    text_block = "\n".join(text_commands)
    text_bytes = text_block.encode("utf-8")
    stream = (
        f"<< /Length {len(text_bytes)} >>\nstream\n{text_block}\nendstream".encode("utf-8")
    )

    write_object(b"<< /Type /Catalog /Pages 2 0 R >>")
    write_object(b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>")
    write_object(
        b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Contents 4 0 R "
        b"/Resources << /Font << /F1 5 0 R >> >> >>"
    )
    write_object(stream)
    write_object(b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>")

    xref_position = buffer.tell()
    buffer.write(f"xref\n0 {len(offsets) + 1}\n".encode("ascii"))
    buffer.write(b"0000000000 65535 f \n")
    for offset in offsets:
        buffer.write(f"{offset:010d} 00000 n \n".encode("ascii"))
    buffer.write(b"trailer\n")
    buffer.write(f"<< /Size {len(offsets) + 1} /Root 1 0 R >>\n".encode("ascii"))
    buffer.write(b"startxref\n")
    buffer.write(f"{xref_position}\n".encode("ascii"))
    buffer.write(b"%%EOF")

    return buffer.getvalue()


def _render_resume_pdf_fallback(document: EnhancedResumeDocument, style_label: str) -> bytes:
    max_lines = 56
    lines: List[str] = []

    def add_blank() -> None:
        if lines and len(lines) < max_lines and lines[-1] != "":
            lines.append("")

    def add_wrapped(text: str, prefix: str = "") -> None:
        if not text or len(lines) >= max_lines:
            return
        wrapper = textwrap.TextWrapper(width=90)
        chunks = wrapper.wrap(text)
        if not chunks:
            return
        first_prefix = prefix
        for chunk in chunks:
            if len(lines) >= max_lines:
                break
            if first_prefix:
                lines.append(f"{first_prefix}{chunk}")
                first_prefix = ""
            else:
                lines.append(chunk)

    title = document.full_name or "Enhanced Resume"
    headline = document.headline or style_label
    lines.extend(filter(None, [title, headline]))
    add_wrapped(f"Layout style: {style_label}")
    add_blank()

    if document.summary:
        lines.append("Summary:")
        add_wrapped(document.summary)
        add_blank()

    if document.core_skills:
        add_wrapped("Core Skills: " + ", ".join(document.core_skills[:12]))
        add_blank()

    for entry in document.experience[:3]:
        header_bits = [part for part in [entry.role, entry.company, entry.dates] if part]
        if header_bits:
            add_wrapped("Experience: " + " | ".join(header_bits))
        for bullet in entry.bullets[:3]:
            add_wrapped(bullet, prefix="- ")
        add_blank()

    for section_label, collection in (
        ("Projects", document.projects),
        ("Education", document.education),
        ("Additional", document.extras),
    ):
        if not collection:
            continue
        lines.append(f"{section_label}:")
        for section in collection[:2]:
            if section.title:
                add_wrapped(section.title, prefix="* ")
            for item in section.items[:2]:
                add_wrapped(item, prefix="- ")
        add_blank()

    return _simple_pdf_from_lines(lines[:max_lines])


def render_enhanced_resume_pdf(document: EnhancedResumeDocument, style: str = "global") -> bytes:
    style_key, preset, theme = _resolve_theme(style)
    style_label = preset.get("label", style_key.title())

    if not _WEASYPRINT_AVAILABLE or CSS is None or HTML is None:
        logger.warning("WeasyPrint unavailable; using simplified PDF fallback renderer.")
        return _render_resume_pdf_fallback(document, style_label)

    html_output = _render_resume_html(document, style_key, style_label, theme)
    css_stylesheet = CSS(string=_build_resume_css(theme))

    try:
        return HTML(string=html_output, base_url=str(TEMPLATE_DIR)).write_pdf(stylesheets=[css_stylesheet])
    except OSError as exc:  # pragma: no cover - missing native deps on Windows
        logger.warning("WeasyPrint OS error detected (%s); using simplified PDF fallback.", exc)
        return _render_resume_pdf_fallback(document, style_label)
    except Exception as exc:  # pragma: no cover - weasyprint fallback
        logger.warning("Primary PDF rendering failed: %s", exc)
        fallback_html = _render_inline_resume_html(document, style_label, theme)
        fallback_css = CSS(string=_build_resume_css(theme))
        try:
            return HTML(string=fallback_html).write_pdf(stylesheets=[fallback_css])
        except OSError as fallback_exc:  # pragma: no cover - missing native deps again
            logger.warning(
                "WeasyPrint fallback OS error (%s); using simplified PDF renderer.",
                fallback_exc,
            )
            return _render_resume_pdf_fallback(document, style_label)
        except Exception:
            logger.warning("WeasyPrint fallback failed; using simplified PDF renderer.")
            return _render_resume_pdf_fallback(document, style_label)


def rewrite_summary(text: str, detected_skills: Sequence[str]) -> str:
    intro = "Impact-focused professional"
    if detected_skills:
        intro += f" with strengths in {', '.join(detected_skills[:4])}"
    intro += "."
    return (
        f"{intro} Demonstrated ability to deliver measurable outcomes, collaborate across teams, "
        "and adapt solutions to emerging market constraints."
    )


async def build_resume_analysis(
    text: str,
) -> Tuple[float, List[str], List[str], List[str], List[str], List[str], str, str]:
    detected, missing = detect_skills(text)
    detected = _rank_detected_skills(text, detected)[:12]
    missing = list(dict.fromkeys(missing))[:12]
    score = score_resume(text, detected)
    tips = generate_improvement_tips(missing, text)
    present_sections, missing_sections = _extract_sections(text)

    organization_notes = []
    if missing_sections:
        organization_notes.append(
            f"Add or expand sections for {', '.join(missing_sections[:4])} so reviewers see a complete profile."
        )
    if present_sections:
        organization_notes.append(
            f"Keep {', '.join(present_sections[:4])} aligned and ordered by recency; use consistent headings."
        )
    if not _has_bullets(text):
        organization_notes.append("Introduce bullet formatting for each role to improve readability.")
    if not organization_notes:
        organization_notes.append("Section structure looks solid—focus on tightening language and metrics.")

    positive_highlights = _extract_positive_highlights(text, detected)
    risk_flags = _derive_risk_flags(text, missing_sections, missing)

    rewritten = rewrite_summary(text, detected)

    ai_payload = await _call_resume_model(text, detected)
    if ai_payload:
        summary = ai_payload.get("summary")
        if isinstance(summary, str) and summary.strip():
            rewritten = summary.strip()

        tips = _merge_unique(tips, _as_list(ai_payload.get("improvementTips")))
        organization_notes = _merge_unique(
            organization_notes,
            _as_list(ai_payload.get("organizationAdvice")),
        )
        risk_flags = _merge_unique(
            risk_flags,
            _as_list(ai_payload.get("riskFlags")),
        )
        positive_highlights = _merge_unique(
            positive_highlights,
            _as_list(ai_payload.get("strengthHighlights")),
        )

        skill_gaps = _as_list(ai_payload.get("skillGaps"))
        if skill_gaps:
            gap_tip = ", ".join(skill_gaps[:4])
            if gap_tip:
                tips = _merge_unique(tips, [f"Highlight hands-on wins showcasing {gap_tip} to match current hiring demand."])

        market_alignment = ai_payload.get("marketAlignment")
        if isinstance(market_alignment, str) and market_alignment.strip():
            organization_notes = _merge_unique(organization_notes, [market_alignment.strip()], limit=6)

    excerpt = text[:400]
    return (
        score,
        detected,
        organization_notes,
        tips,
        positive_highlights,
        risk_flags,
        rewritten,
        excerpt,
    )


async def persist_resume_analysis(
    session: AsyncSession,
    user: User,
    filename: str | None,
    score: float,
    detected_skills: Sequence[str],
    tips: Sequence[str],
    rewritten_summary: str,
    excerpt: str,
) -> ResumeHistory:

    history = ResumeHistory(
        user_id=user.id,
        original_filename=filename,
        score=score,
        skills_detected=",".join(detected_skills),
        suggestions="\n".join(tips),
        rewritten_summary=rewritten_summary,
        content_excerpt=excerpt,
    )
    session.add(history)
    await session.flush()
    return history
