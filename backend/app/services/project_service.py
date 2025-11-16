from __future__ import annotations

import asyncio
import json
import logging
import random
import re
from typing import Any, Dict, List, Optional, Sequence, Tuple, TYPE_CHECKING

import httpx
from sqlalchemy.ext.asyncio import AsyncSession

from ..core.config import get_settings
from ..data.project_examples import (
    ALL_PROJECT_EXAMPLES,
    ROLE_KEYWORDS,
    ProjectExample,
    get_all_project_examples,
)

if TYPE_CHECKING:
    from ..models import OnboardingProgress

settings = get_settings()
logger = logging.getLogger(__name__)


MARKET_THEMES = [
    "AI safety and observability",
    "climate resilience tech",
    "fintech inclusion",
    "supply chain automation",
    "developer productivity",
    "health tech analytics",
]


FALLBACK_PROJECTS: Dict[str, List[Dict[str, Any]]] = {
    "enhance": [
        {
            "title": "Observability Copilot for Microservices",
            "description": "Build a dashboard that ingests distributed tracing data and flags anomalies using lightweight ML models.",
            "tech_stack": ["TypeScript", "React", "FastAPI", "PostgreSQL", "OpenTelemetry"],
            "difficulty": "senior",
            "outcome": "Showcases AI-assisted operations and measurable MTTR improvements.",
            "why_market_relevant": "Platform teams in 2025 prioritise AI-assisted reliability tooling as cloud spend scrutiny increases.",
        },
        {
            "title": "Predictive Hiring Insights for Talent Teams",
            "description": "Create a privacy-aware analytics layer that scores candidates using skill embeddings and fairness checks.",
            "tech_stack": ["Python", "LangChain", "Pandas", "Supabase", "Next.js"],
            "difficulty": "intermediate",
            "outcome": "Demonstrates responsible AI and business impact for HR tech scale-ups.",
            "why_market_relevant": "Companies demand quantifiable hiring quality improvements while meeting global AI regulations.",
        },
        {
            "title": "GreenOps Cost Optimiser",
            "description": "Optimise cloud workloads by correlating carbon intensity data with compute schedules and autoscaling policies.",
            "tech_stack": ["Go", "Terraform", "AWS", "Prometheus", "Grafana"],
            "difficulty": "advanced",
            "outcome": "Signals systems thinking and climate-aligned engineering outcomes.",
            "why_market_relevant": "Sustainable engineering is becoming a board-level OKR for enterprises and unicorns alike.",
        },
    ],
    "explore": [
        {
            "title": "Digital Health Triage Assistant",
            "description": "Prototype a multilingual symptom triage chatbot tuned for emerging markets with offline-first support.",
            "tech_stack": ["Flutter", "Python", "FastAPI", "LLM fine-tuning", "Redis"],
            "difficulty": "intermediate",
            "outcome": "Signals ability to launch AI features under bandwidth constraints.",
            "why_market_relevant": "Telehealth adoption in 2025 hinges on inclusive, AI-powered triage experiences.",
        },
        {
            "title": "Carbon Credit Traceability Ledger",
            "description": "Track carbon credit issuance and retirement with verifiable attestations and open data APIs.",
            "tech_stack": ["Rust", "Substrate", "GraphQL", "TimescaleDB"],
            "difficulty": "advanced",
            "outcome": "Highlights emerging tech curiosity with measurable impact on climate transparency.",
            "why_market_relevant": "Climate finance needs tamper-proof, auditable infrastructure as regulations tighten globally.",
        },
        {
            "title": "Inclusive Finance Insights",
            "description": "Analyse regional open-banking datasets to uncover underserved segments and recommend product experiments.",
            "tech_stack": ["Python", "dbt", "DuckDB", "Power BI", "Azure"],
            "difficulty": "moderate",
            "outcome": "Blends data storytelling with business outcomes for product analytics roles.",
            "why_market_relevant": "Fintech funding favours data-driven inclusion plays across MENA and sub-Saharan Africa.",
        },
    ],
}


def _sample_fallback_projects(mode: str, limit: int = 3) -> List[Dict[str, Any]]:
    pool = FALLBACK_PROJECTS.get(mode, FALLBACK_PROJECTS["enhance"])
    sample_size = min(limit, len(pool))
    return random.sample(pool, sample_size) if len(pool) > sample_size else list(pool)


async def _call_project_model(payload: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    if not settings.ollama_url or not settings.project_recommendation_model:
        return None

    base_url = str(settings.ollama_url).rstrip("/")
    timeout = httpx.Timeout(45.0, connect=10.0, read=45.0)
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
            logger.warning(
                "Project recommendation model timed out (attempt %s/%s)",
                attempt,
                max_attempts,
            )
        except Exception as exc:  # pragma: no cover - network guard
            last_error = exc
            logger.warning(
                "Project recommendation model failed (attempt %s/%s, %s): %s",
                attempt,
                max_attempts,
                exc.__class__.__name__,
                exc,
            )
        else:
            raw = data.get("response") or data.get("message") or ""
            if isinstance(raw, dict):
                raw = raw.get("content", "")
            if isinstance(raw, str):
                raw = raw.strip()
            if not raw:
                logger.warning("Project model returned empty payload")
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
                logger.warning("Project model response not JSON: %s", raw[:200])
                return None
            return parsed

        if attempt < max_attempts:
            await asyncio.sleep(1.0 * attempt)

    if last_error:
        logger.warning(
            "Project recommendation model exhausted retries (%s attempts, %s): %s",
            max_attempts,
            last_error.__class__.__name__ if last_error else "unknown",
            last_error,
        )
    return None


def _retrieve_relevant_project_examples(
    target_role: Optional[str],
    skills: List[str],
    experience_level: Optional[str],
    region: Optional[str],
    limit: int = 5
) -> List[str]:
    """
    RAG (Retrieval-Augmented Generation) function to find relevant project examples.
    
    This retrieves the most relevant project examples from our curated database
    based on the user's occupation, skills, experience level, and region.
    Retrieved examples are injected into the LLM prompt to provide concrete patterns.
    
    Args:
        target_role: User's target role from onboarding
        skills: List of user's skills
        experience_level: junior, intermediate, senior, staff
        region: User's region for region-specific examples
        limit: Maximum number of examples to retrieve
    
    Returns:
        List of formatted example strings for prompt injection
    """
    role_lower = (target_role or "").lower()
    skills_lower = [s.lower() for s in skills]
    exp_lower = (experience_level or "intermediate").lower()
    region_lower = (region or "global").lower()
    
    # Map user's role to standardized role categories
    detected_role = None
    for role, keywords in ROLE_KEYWORDS.items():
        if any(keyword in role_lower for keyword in keywords):
            detected_role = role
            break
    
    # Score each project example by relevance
    scored_examples: List[Tuple[int, ProjectExample]] = []
    
    for example in ALL_PROJECT_EXAMPLES:
        score = 0
        
        # Role match (highest weight)
        if detected_role and example["role"] == detected_role:
            score += 10
        
        # Experience level match
        if example["experience_level"] == exp_lower:
            score += 5
        elif abs(_exp_level_to_int(example["experience_level"]) - _exp_level_to_int(exp_lower)) == 1:
            # Adjacent experience level (e.g., junior to intermediate)
            score += 2
        
        # Regional relevance
        if example["region_focus"] == "global":
            score += 2
        elif region_lower in example["region_focus"]:
            score += 5
        
        # Technology/skill overlap
        example_tech_lower = [t.lower() for t in example["technologies"]]
        tech_matches = sum(
            1 for skill in skills_lower
            if any(skill in tech or tech in skill for tech in example_tech_lower)
        )
        score += tech_matches * 3
        
        if score > 0:
            scored_examples.append((score, example))
    
    # Sort by score (descending) and return top examples
    scored_examples.sort(key=lambda x: x[0], reverse=True)
    
    # Format examples for prompt injection
    formatted_examples = []
    for score, example in scored_examples[:limit]:
        formatted = (
            f"**{example['title']}** ({example['difficulty']}, {example['experience_level']})\n"
            f"Description: {example['description']}\n"
            f"Tech Stack: {', '.join(example['technologies'])}\n"
            f"Outcome: {example['outcome']}\n"
            f"Market Relevance: {example['why_market_relevant']}"
        )
        formatted_examples.append(formatted)
    
    logger.info(
        "Retrieved %d relevant project examples (role: %s, experience: %s, region: %s)",
        len(formatted_examples),
        detected_role or "unknown",
        exp_lower,
        region_lower,
    )
    
    return formatted_examples


def _exp_level_to_int(level: str) -> int:
    """Convert experience level to integer for comparison."""
    mapping = {"junior": 1, "intermediate": 2, "senior": 3, "staff": 4, "expert": 4}
    return mapping.get(level.lower(), 2)


def _extract_onboarding_context_deprecated(onboarding: Optional["OnboardingProgress"]) -> Dict[str, Any]:
    """
    DEPRECATED: Use UserContextService.get_context() instead.
    
    Extract relevant context from user's onboarding responses.
    
    Returns:
        Dict with target_role, experience_level, skills, and region
    """
    if not onboarding or not onboarding.responses:
        return {
            "target_role": None,
            "experience_level": "intermediate",
            "skills": [],
            "region": None,
        }
    
    responses = onboarding.responses
    
    # Extract from foundations stage
    foundations = responses.get("foundations", {})
    target_role = foundations.get("target_role")
    experience_level = foundations.get("experience_level", "intermediate")
    
    # Extract from story_strengths stage
    story_strengths = responses.get("story_strengths", {})
    key_strengths = story_strengths.get("key_strengths", [])
    skills_to_improve = story_strengths.get("skills_to_improve", [])
    
    # Combine skills
    all_skills = []
    if isinstance(key_strengths, list):
        all_skills.extend(key_strengths)
    if isinstance(skills_to_improve, list):
        all_skills.extend(skills_to_improve)
    
    # Extract from experience_builder stage
    experience_builder = responses.get("experience_builder", {})
    technical_skills = experience_builder.get("technical_skills", [])
    if isinstance(technical_skills, list):
        all_skills.extend(technical_skills)
    
    return {
        "target_role": target_role,
        "experience_level": experience_level,
        "skills": all_skills,
        "region": None,  # Will be passed from user model
    }


async def _extract_user_context(user_id: int, db: AsyncSession) -> Dict[str, Any]:
    """
    Extract user context using UserContextService.
    
    Replaces _extract_onboarding_context with centralized context retrieval.
    
    Args:
        user_id: User ID
        db: Database session
    
    Returns:
        Dict with target_role, experience_level, skills, and region
    """
    from .user_context_service import UserContextService
    
    context = await UserContextService.get_context(user_id, db)
    
    if not context:
        return {
            "target_role": None,
            "experience_level": "intermediate",
            "skills": [],
            "region": None,
        }
    
    return {
        "target_role": context.target_role,
        "experience_level": context.experience_description,
        "skills": context.technical_skills or [],
        "region": context.region.value if context.region else None,
    }


def _build_payload(
    mode: str,
    skills: List[str],
    roles: List[str],
    industry: Optional[str],
    onboarding_context: Optional[Dict[str, Any]] = None,
    region: Optional[str] = None,
) -> Dict[str, Any]:
    """Build LLM payload with RAG-enhanced examples and onboarding context."""
    focus = ", ".join(skills) if skills else "generalist"
    roles_text = ", ".join(roles) if roles else "product and engineering roles"
    ambition = "deepen current strengths" if mode == "enhance" else "explore emerging domains"
    industry_line = industry or "growth-stage startups"

    # Extract context from onboarding
    if onboarding_context:
        target_role = onboarding_context.get("target_role")
        experience_level = onboarding_context.get("experience_level", "intermediate")
        onboarding_skills = onboarding_context.get("skills", [])
        
        # Merge skills from request and onboarding
        all_skills = list(set(skills + onboarding_skills))
        if all_skills:
            focus = ", ".join(all_skills)
        
        # Use onboarding target role if roles not specified
        if not roles and target_role:
            roles_text = target_role
    else:
        target_role = None
        experience_level = "intermediate"
    
    # RAG: Retrieve relevant project examples
    relevant_examples = _retrieve_relevant_project_examples(
        target_role=target_role or (roles[0] if roles else None),
        skills=skills,
        experience_level=experience_level,
        region=region,
        limit=3
    )
    
    examples_text = ""
    if relevant_examples:
        numbered_examples = "\n\n".join(f"{i+1}. {ex}" for i, ex in enumerate(relevant_examples))
        examples_text = f"""

STUDY THESE {len(relevant_examples)} HIGH-QUALITY PROJECT EXAMPLES (match this caliber):
{numbered_examples}

Your suggestions should be of similar quality, specificity, and market relevance.
"""

    system_prompt = (
        "You are a career coach recommending portfolio-ready software projects. "
        "Return JSON with keys: projects (array of objects with title, description, techStack, difficulty, outcome, whyMarketRelevant), "
        "and coaching (string). Align ideas with 2025 market demand and the user's actual background."
    )

    user_prompt = (
        f"Candidate profile:\n"
        f"- Career goal: {ambition}\n"
        f"- Experience level: {experience_level}\n"
        f"- Current strengths: {focus}\n"
        f"- Target roles: {roles_text}\n"
        f"- Industry focus: {industry_line}\n"
        f"- Region: {region or 'global'}\n\n"
        f"Market themes to consider: {', '.join(MARKET_THEMES)}.\n"
        f"{examples_text}\n"
        "Provide 3 projects tailored to this candidate's background, each with:\n"
        "- Clear business narrative and problem statement\n"
        "- Measurable outcome with specific metrics\n"
        "- Explicit tech stack matching their skills\n"
        "- Difficulty appropriate for their experience level\n"
        "- Market relevance explanation for 2025 hiring landscape"
    )

    return {
        "model": settings.project_recommendation_model,
        "system": system_prompt,
        "prompt": user_prompt,
        "stream": False,
        "format": "json",
    }


def _normalise_projects(payload: Dict[str, Any]) -> List[Dict[str, Any]]:
    projects = payload.get("projects")
    if not isinstance(projects, list):
        return []
    normalised: List[Dict[str, Any]] = []
    for item in projects:
        if not isinstance(item, dict):
            continue
        title = str(item.get("title", "")).strip()
        description = str(item.get("description", "")).strip()
        if not title or not description:
            continue
        tech_stack_raw = item.get("techStack")
        if isinstance(tech_stack_raw, list):
            tech_stack = [str(element).strip() for element in tech_stack_raw if str(element).strip()]
        elif isinstance(tech_stack_raw, str):
            tech_stack = [part.strip() for part in tech_stack_raw.split(",") if part.strip()]
        else:
            tech_stack = []
        normalised.append(
            {
                "title": title,
                "description": description,
                "tech_stack": tech_stack,
                "difficulty": str(item.get("difficulty", "intermediate")).strip() or "intermediate",
                "outcome": str(item.get("outcome", "Show measurable impact.")).strip(),
                "why_market_relevant": str(item.get("whyMarketRelevant", "Aligns with 2025 hiring demand.")).strip(),
            }
        )
    return normalised


async def suggest_projects(
    mode: str,
    skills: List[str],
    roles: List[str],
    industry: Optional[str],
    user_id: Optional[int] = None,
    db: Optional[AsyncSession] = None,
    region: Optional[str] = None,
) -> Dict[str, Any]:
    """
    Suggest portfolio projects personalized to user's occupation and experience.
    
    Uses RAG to retrieve relevant examples and injects user context data
    (target role, experience level, skills) to generate highly personalized suggestions.
    
    Args:
        mode: 'enhance' or 'explore'
        skills: User's current skills
        roles: Target roles
        industry: Target industry
        user_id: User ID for personalization (optional)
        db: Database session (required if user_id provided)
        region: User's region for regional examples
    
    Returns:
        Dict with mode, projects list, and coaching advice
    """
    mode_key = mode if mode in ("enhance", "explore") else "enhance"
    
    # Extract user context from UserProfile
    onboarding_context = None
    if user_id and db:
        onboarding_context = await _extract_user_context(user_id, db)
    
    payload = _build_payload(mode_key, skills, roles, industry, onboarding_context, region)
    ai_response = await _call_project_model(payload)

    if ai_response:
        projects = _normalise_projects(ai_response)
        if projects:
            coaching = str(ai_response.get("coaching", "Ship one project end-to-end and track impact metrics.")).strip()
            return {
                "mode": mode_key,
                "projects": projects,
                "coaching": coaching or "Translate each project into quantified resume bullets.",
            }

    fallback_projects = _sample_fallback_projects(mode_key)
    
    # Personalized coaching based on onboarding
    coaching_hint = (
        "Pair each project with a published case study and capture before/after metrics to differentiate your portfolio."
    )
    if onboarding_context:
        exp_level = onboarding_context.get("experience_level", "intermediate")
        target_role = onboarding_context.get("target_role")
        
        if exp_level == "junior":
            coaching_hint = (
                "Focus on completing 1-2 projects end-to-end with clear metrics. Quality over quantity at this stage. "
                "Document your learning process and technical decisions."
            )
        elif target_role:
            coaching_hint = (
                f"Choose projects that directly address {target_role} responsibilities. "
                f"Include quantifiable outcomes that would impress hiring managers in this field."
            )
    
    if industry:
        coaching_hint += (
            f" Frame your portfolio around {industry} problems and quantify adoption or revenue influence for credibility."
        )
    
    return {
        "mode": mode_key,
        "projects": fallback_projects,
        "coaching": coaching_hint,
    }


def _build_help_payload(project: Dict[str, Any], mode: str) -> Dict[str, Any]:
    title = project.get("title") or "Portfolio project"
    description = project.get("description") or ""
    tech_stack = project.get("tech_stack") or []
    outcome = project.get("outcome") or "Show measurable impact."
    difficulty = project.get("difficulty") or "intermediate"

    tech_line = ", ".join(tech_stack) if tech_stack else "select technologies aligned with your profile"
    ambition = "strengthen current strengths" if mode == "enhance" else "explore new frontiers"

    system_prompt = (
        "You are a staff-level engineering mentor designing execution roadmaps for portfolio projects. "
        "Return JSON with keys: steps (ordered list of 5-7 actionable sentences) and tips (list of 3-5 short insights). "
        "Steps must be sequential, focus on delivery, validation, and storytelling. Tips should cover differentiation, metrics, and risk mitigation. "
        "Do not include numbering characters inside the strings."
    )

    user_prompt = (
        f"Project title: {title}.\n"
        f"Context: Candidate wants to {ambition}.\n"
        f"Difficulty: {difficulty}.\n"
        f"Outcome goal: {outcome}.\n"
        f"Expected tech stack: {tech_line}.\n"
        f"Project description: {description}.\n"
        "Provide direct execution guidance covering discovery, architecture, implementation, validation, and storytelling."
    )

    return {
        "model": settings.project_recommendation_model,
        "system": system_prompt,
        "prompt": user_prompt,
        "stream": False,
        "format": "json",
    }


def _coerce_string_list(value: Any) -> List[str]:
    if isinstance(value, list):
        cleaned: List[str] = []
        for item in value:
            text = str(item).strip()
            if not text:
                continue
            cleaned.append(text)
        return cleaned
    if isinstance(value, str):
        parts = [segment.strip() for segment in re.split(r"[\n\r]+", value) if segment.strip()]
        return parts
    return []


def _fallback_project_help(project: Dict[str, Any], mode: str) -> Dict[str, List[str]]:
    title = project.get("title") or "Your project"
    outcome = project.get("outcome") or "Show measurable impact."
    description = project.get("description") or ""
    tech_stack = project.get("tech_stack") or []

    stack_hint = ", ".join(tech_stack) if tech_stack else "the agreed tech stack"

    steps = [
        f"Define the problem statement for {title} with success metrics tied to {outcome.lower()}.",
        f"Map the solution scope by breaking down core features and drafting lightweight architecture diagrams covering {stack_hint}.",
        "Prototype the highest-risk component first and validate technical feasibility end-to-end",
        "Implement remaining features with instrumentation for usage, performance, and outcome metrics",
        "Run a pilot with real or simulated users, capture learnings, and iterate on the narrative before publishing the case study",
    ]

    tips = [
        "Anchor every milestone to measurable impact and capture before/after baselines.",
        "Document tradeoffs and technical bets so you can discuss decisions in interviews.",
        "Package the project as a story: problem, solution, metrics, and what you would ship next.",
    ]

    if mode == "explore":
        tips.append("Highlight what you learned about the domain and how you de-risked unfamiliar tech.")
    else:
        tips.append("Contrast the project with your current strengths to show depth and mastery.")

    if description:
        tips.append("Keep discovery notes so stakeholder context from the brief stays connected to implementation choices.")

    return {"steps": steps, "tips": tips}


async def generate_project_help(
    mode: str,
    title: str,
    description: str,
    tech_stack: Sequence[str],
    outcome: Optional[str],
    difficulty: Optional[str],
) -> Dict[str, Any]:
    tech_items = list(tech_stack) if tech_stack else []
    project_payload = {
        "title": title,
        "description": description,
        "tech_stack": tech_items,
        "outcome": outcome,
        "difficulty": difficulty,
    }

    if not settings.project_recommendation_model or not settings.ollama_url:
        fallback = _fallback_project_help(project_payload, mode)
        return {"title": title, **fallback}

    ai_payload = _build_help_payload(project_payload, mode)
    ai_response = await _call_project_model(ai_payload)

    if ai_response:
        steps = _coerce_string_list(
            ai_response.get("steps")
            or ai_response.get("executionPlan")
            or ai_response.get("plan")
        )
        tips = _coerce_string_list(
            ai_response.get("tips")
            or ai_response.get("advice")
            or ai_response.get("guidance")
        )

        if steps and tips:
            return {"title": title, "steps": steps[:7], "tips": tips[:5]}

    fallback = _fallback_project_help(project_payload, mode)
    return {"title": title, **fallback}
