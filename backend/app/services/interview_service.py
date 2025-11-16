from __future__ import annotations
import asyncio
import json
import uuid
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple, TYPE_CHECKING
import logging
import random
from pathlib import Path

import httpx
from sqlalchemy.ext.asyncio import AsyncSession

from ..core.config import get_settings
from ..schemas.interview import InterviewFeedback, InterviewQuestion
from ..utils.skills import SKILL_DICTIONARY

if TYPE_CHECKING:
    from ..models import OnboardingProgress

settings = get_settings()
logger = logging.getLogger(__name__)


@dataclass
class InterviewSession:
    session_id: str
    role: str
    region: str
    questions: List[InterviewQuestion]
    answers: Dict[str, str] = field(default_factory=dict)
    total_questions: int = 6
    _prefetch_queue: Optional[asyncio.Queue] = None
    _producer_task: Optional[asyncio.Task] = None


DEFAULT_QUESTION_BANK: Dict[str, Dict[str, List[Dict[str, str]]]] = {
    "software engineer": {
        "africa": [
            {
                "topic": "problem solving",
                "question": "Describe a time you shipped software with limited infrastructure and how you mitigated constraints.",
            },
            {
                "topic": "collaboration",
                "question": "How do you partner with product teams when requirements change daily?",
            },
            {
                "topic": "delivery",
                "question": "Walk me through the most complex feature you delivered for an emerging market customer—how did you adapt it for bandwidth or device limitations?",
            },
            {
                "topic": "leadership",
                "question": "Share a moment when you mentored or unblocked a teammate to keep a release on track.",
            },
            {
                "topic": "incident response",
                "question": "Tell me about a production incident you owned end-to-end. How did you triage, communicate, and prevent repeat issues?",
            },
            {
                "topic": "results",
                "question": "What measurable impact did your last major launch have on customer adoption or revenue? Include the metrics you tracked.",
            },
        ],
        "default": [
            {
                "topic": "architecture",
                "question": "Explain a system you designed end-to-end and the trade-offs you made.",
            },
            {
                "topic": "quality",
                "question": "How do you ensure reliability when working with distributed teams?",
            },
            {
                "topic": "execution",
                "question": "Describe how you break down a loosely defined project into milestones and keep stakeholders aligned.",
            },
            {
                "topic": "scalability",
                "question": "Give an example of scaling an API or service for 10x traffic—what bottlenecks did you find and fix?",
            },
            {
                "topic": "inclusion",
                "question": "Share a time you created an inclusive environment across time zones or cultures on your team.",
            },
            {
                "topic": "learning",
                "question": "What is the last significant technical skill you picked up, and how did it change your approach to engineering problems?",
            },
        ],
    },
    "product manager": {
        "mena": [
            {
                "topic": "market fit",
                "question": "How would you validate a fintech product for underbanked customers?",
            },
            {
                "topic": "roadmapping",
                "question": "Describe how you aligned stakeholders around a roadmap when engineering capacity was constrained.",
            },
            {
                "topic": "growth",
                "question": "Tell me about an experiment you ran to drive engagement in a price-sensitive region. What did you learn?",
            },
        ],
        "default": [
            {
                "topic": "prioritization",
                "question": "Walk me through how you prioritize features when data is scarce.",
            },
            {
                "topic": "customer obsession",
                "question": "Share an example of a time customer feedback forced you to rethink the product direction.",
            },
            {
                "topic": "execution",
                "question": "How do you coordinate design, engineering, and go-to-market when launch dates shift week to week?",
            },
            {
                "topic": "metrics",
                "question": "Describe the north-star metric for your last product and how you influenced it quarter over quarter.",
            },
        ],
    },
}

DEFAULT_QUESTION_COUNT = 6
DEFAULT_GENERATION_MODEL = "llama3"


# ============================================================================
# RAG: INTERVIEW QUESTION EXAMPLES BY ROLE AND EXPERIENCE
# ============================================================================

INTERVIEW_QUESTION_EXAMPLES: Dict[str, Dict[str, List[Dict[str, str]]]] = {
    "software_engineer_junior": {
        "global": [
            {
                "question": "Tell me about a time you debugged a challenging bug in your code. What was your process?",
                "topic": "problem solving",
                "why_relevant": "Tests systematic debugging approach and learning from mistakes—key for junior engineers.",
            },
            {
                "question": "Describe a feature you built from scratch. What challenges did you face and how did you overcome them?",
                "topic": "delivery",
                "why_relevant": "Assesses end-to-end ownership, technical decisions, and ability to ship under ambiguity.",
            },
            {
                "question": "Share an example of receiving critical code review feedback. How did you respond?",
                "topic": "growth",
                "why_relevant": "Evaluates coachability, receptiveness to feedback, and collaborative mindset.",
            },
        ],
    },
    "software_engineer_intermediate": {
        "global": [
            {
                "question": "Walk me through a system design decision you made that had significant performance or scalability implications. What trade-offs did you consider?",
                "topic": "architecture",
                "why_relevant": "Tests architectural thinking, trade-off analysis, and understanding of production systems at scale.",
            },
            {
                "question": "Describe a time you had to refactor legacy code. How did you balance improving the codebase with delivering new features?",
                "topic": "technical leadership",
                "why_relevant": "Assesses ability to improve existing systems, manage technical debt, and prioritize effectively.",
            },
            {
                "question": "Tell me about an incident where your code caused a production issue. How did you handle it?",
                "topic": "incident response",
                "why_relevant": "Evaluates accountability, debugging under pressure, and learning from failures.",
            },
        ],
        "africa": [
            {
                "question": "Describe how you optimized an application for low-bandwidth environments or limited device capabilities.",
                "topic": "optimization",
                "why_relevant": "Critical for African markets—tests understanding of connectivity constraints and mobile-first design.",
            },
            {
                "question": "Share an example of integrating a local payment provider (like M-Pesa or MTN Mobile Money). What challenges did you encounter?",
                "topic": "integration",
                "why_relevant": "Africa-specific technical challenge requiring API integration skills and understanding of fintech landscape.",
            },
        ],
    },
    "software_engineer_senior": {
        "global": [
            {
                "question": "Describe a technical decision you made that had long-term architectural consequences. Knowing what you know now, would you make the same choice?",
                "topic": "strategic thinking",
                "why_relevant": "Tests ability to think long-term, anticipate future needs, and learn from past decisions.",
            },
            {
                "question": "Tell me about a time you mentored or unblocked a teammate who was struggling. What was your approach?",
                "topic": "leadership",
                "why_relevant": "Assesses leadership, teaching ability, and commitment to team growth—key for senior roles.",
            },
            {
                "question": "Walk me through a system you designed end-to-end that handled significant scale. What were the key bottlenecks and how did you address them?",
                "topic": "scalability",
                "why_relevant": "Evaluates system design expertise, performance optimization, and production operations experience.",
            },
        ],
    },
    "product_manager_intermediate": {
        "global": [
            {
                "question": "Describe a time you had to prioritize between multiple high-impact features with limited engineering capacity. How did you decide?",
                "topic": "prioritization",
                "why_relevant": "Core PM skill—tests ability to make data-driven decisions under resource constraints.",
            },
            {
                "question": "Tell me about a feature launch that didn't meet expectations. What did you learn and what would you do differently?",
                "topic": "learning",
                "why_relevant": "Evaluates adaptability, data interpretation, and willingness to iterate based on user feedback.",
            },
            {
                "question": "Share an example of aligning stakeholders (design, engineering, sales) around a product roadmap when everyone had conflicting priorities.",
                "topic": "stakeholder management",
                "why_relevant": "Tests communication, influence, and ability to drive consensus across functions.",
            },
        ],
        "africa": [
            {
                "question": "How would you validate a product idea for underserved or underbanked customers with limited access to internet?",
                "topic": "market validation",
                "why_relevant": "Africa-specific challenge requiring creative research methods and understanding of local contexts.",
            },
        ],
    },
    "data_scientist_intermediate": {
        "global": [
            {
                "question": "Describe a machine learning model you deployed to production. How did you monitor its performance and handle model drift?",
                "topic": "ml operations",
                "why_relevant": "Tests end-to-end ML lifecycle knowledge beyond model training—critical for production roles.",
            },
            {
                "question": "Tell me about a time your analysis changed a business decision. How did you communicate your findings to non-technical stakeholders?",
                "topic": "impact",
                "why_relevant": "Assesses ability to drive business value and communicate complex insights clearly.",
            },
            {
                "question": "Share an example of dealing with biased or poor-quality data. How did you address it?",
                "topic": "data quality",
                "why_relevant": "Real-world data is messy—tests practical problem-solving and data engineering skills.",
            },
        ],
    },
}


def _retrieve_relevant_interview_examples(
    target_role: Optional[str],
    experience_level: Optional[str],
    region: Optional[str],
    limit: int = 3
) -> List[str]:
    """
    RAG (Retrieval-Augmented Generation) function to find relevant interview question examples.
    
    Uses vector similarity search to retrieve the most relevant example questions
    from our knowledge base, then falls back to dictionary lookup if vector search fails.
    
    Args:
        target_role: User's target role (e.g., "Software Engineer", "Product Manager")
        experience_level: junior, intermediate, senior, staff
        region: User's region for region-specific questions
        limit: Maximum number of examples to retrieve
    
    Returns:
        List of formatted example strings with context for prompt injection
    """
    role_lower = (target_role or "").lower()
    exp_lower = (experience_level or "intermediate").lower()
    region_lower = (region or "global").lower()
    
    # Try vector-based RAG first (semantic search)
    try:
        vector_examples = _retrieve_via_vector_search(
            query=f"{target_role} {experience_level} {region} interview questions",
            limit=limit
        )
        if vector_examples:
            logger.info(
                "Retrieved %d interview examples via vector search (role: %s, level: %s, region: %s)",
                len(vector_examples),
                target_role,
                exp_lower,
                region_lower,
            )
            return vector_examples
    except Exception as e:
        logger.warning("Vector search failed, falling back to dictionary lookup: %s", e)
    
    # Fallback to dictionary-based lookup
    role_key = None
    if "software" in role_lower or "engineer" in role_lower or "developer" in role_lower:
        role_key = f"software_engineer_{exp_lower}"
    elif "product" in role_lower and "manager" in role_lower:
        role_key = f"product_manager_{exp_lower}"
    elif "data" in role_lower and ("scientist" in role_lower or "analyst" in role_lower):
        role_key = f"data_scientist_{exp_lower}"
    
    # Try exact match first, then fallback to intermediate if not found
    examples_for_role = INTERVIEW_QUESTION_EXAMPLES.get(role_key)
    if not examples_for_role:
        # Fallback to intermediate level
        base_role = role_key.rsplit("_", 1)[0] if role_key else "software_engineer"
        role_key = f"{base_role}_intermediate"
        examples_for_role = INTERVIEW_QUESTION_EXAMPLES.get(role_key, {})
    
    # Get region-specific examples first, then global
    examples = []
    if region_lower in examples_for_role:
        examples.extend(examples_for_role[region_lower])
    if "global" in examples_for_role:
        examples.extend(examples_for_role["global"])
    
    # Limit and format
    selected = examples[:limit]
    
    formatted_examples = []
    for ex in selected:
        formatted = (
            f"**Question**: {ex['question']}\n"
            f"**Topic**: {ex['topic']}\n"
            f"**Why Relevant**: {ex['why_relevant']}"
        )
        formatted_examples.append(formatted)
    
    logger.info(
        "Retrieved %d interview question examples via dictionary (role: %s, experience: %s, region: %s)",
        len(formatted_examples),
        role_key or "unknown",
        exp_lower,
        region_lower,
    )
    
    return formatted_examples


def _retrieve_via_vector_search(query: str, limit: int = 3) -> List[str]:
    """
    Retrieve relevant interview examples using vector similarity search.
    
    Args:
        query: Search query (e.g., "software engineer senior interview questions")
        limit: Maximum number of results to return
    
    Returns:
        List of formatted example strings
    """
    try:
        # Import AI modules
        import sys
        from pathlib import Path
        
        root_candidates = [Path.cwd(), Path(__file__).resolve().parents[3]]
        for cand in root_candidates:
            if (cand / "ai").exists():
                if str(cand) not in sys.path:
                    sys.path.insert(0, str(cand))
                break
        
        from ai.pipelines.retrieval import search_index
        from ai.settings import AISettings
        
        # Load AI settings
        ai_settings = AISettings.load("ai/.env.ai")
        index_dir = Path("ai/index")
        
        # Search vector store
        hits = search_index(index_dir, query, top_k=limit, settings=ai_settings)
        
        if not hits:
            return []
        
        formatted_examples = []
        for item, score in hits:
            # Format with relevance score
            formatted = (
                f"**Question**: {item.text}\n"
                f"**Relevance Score**: {score:.2f}\n"
                f"**Source**: {item.id}\n"
                f"**Context**: {item.meta.get('context', 'General interview question')}"
            )
            formatted_examples.append(formatted)
        
        return formatted_examples
    
    except Exception as e:
        logger.debug("Vector search not available: %s", e)
        return []


def _extract_onboarding_context_deprecated(onboarding: Optional["OnboardingProgress"]) -> Dict[str, any]:
    """
    DEPRECATED: Use UserContextService.get_context() instead.
    
    Extract relevant context from user's onboarding responses for interview personalization.
    
    Returns:
        Dict with target_role, experience_level, and key_strengths
    """
    if not onboarding or not onboarding.responses:
        return {
            "target_role": None,
            "experience_level": "intermediate",
            "key_strengths": [],
        }
    
    responses = onboarding.responses
    
    # Extract from foundations stage
    foundations = responses.get("foundations", {})
    target_role = foundations.get("target_role")
    experience_level = foundations.get("experience_level", "intermediate")
    
    # Extract from story_strengths stage
    story_strengths = responses.get("story_strengths", {})
    key_strengths = story_strengths.get("key_strengths", [])
    if not isinstance(key_strengths, list):
        key_strengths = []
    
    return {
        "target_role": target_role,
        "experience_level": experience_level,
        "key_strengths": key_strengths,
    }


async def _extract_user_context(user_id: int, db: AsyncSession) -> Dict[str, any]:
    """
    Extract user context using UserContextService.
    
    Replaces _extract_onboarding_context with centralized context retrieval.
    
    Args:
        user_id: User ID
        db: Database session
    
    Returns:
        Dict with target_role, experience_level, and key_strengths
    """
    try:
        from .user_context_service import UserContextService
        
        context = await UserContextService.get_context(user_id, db)
        
        if not context:
            return {
                "target_role": None,
                "experience_level": "intermediate",
                "key_strengths": [],
            }
        
        return {
            "target_role": context.target_role,
            "experience_level": context.experience_description,
            "key_strengths": context.key_strengths or [],
        }
    except Exception as e:
        # Gracefully handle missing tables or other DB errors
        logger.warning("Could not fetch user context (table may not exist): %s", e)
        try:
            await db.rollback()
        except Exception:
            pass
        return {
            "target_role": None,
            "experience_level": "intermediate",
            "key_strengths": [],
        }


def _normalize_entry(entry: Dict[str, str]) -> Optional[Dict[str, str]]:
    question_text = str(entry.get("question", "")).strip()
    if not question_text:
        return None

    try:
        suggested_time = int(entry.get("suggested_time_seconds", 120))
    except (TypeError, ValueError):
        suggested_time = 120

    return {
        "question": question_text,
        "topic": str(entry.get("topic", "general")).strip() or "general",
        "suggested_time_seconds": max(suggested_time, 30),
    }


def _load_question_bank() -> Dict[str, Dict[str, List[Dict[str, str]]]]:
    data_path = Path(__file__).parent.parent / "data" / "interview_questions.json"
    if data_path.exists():
        try:
            with open(data_path, "r", encoding="utf-8") as f:
                raw = json.load(f)
            normalized: Dict[str, Dict[str, List[Dict[str, str]]]] = {}
            for role, regions in raw.items():
                role_key = str(role).lower()
                normalized[role_key] = {}
                if not isinstance(regions, dict):
                    continue
                for region, items in regions.items():
                    region_key = str(region).lower()
                    entries: List[Dict[str, str]] = []
                    if isinstance(items, list):
                        for item in items:
                            if isinstance(item, dict):
                                normalized_entry = _normalize_entry(item)
                                if normalized_entry:
                                    entries.append(normalized_entry)
                    if entries:
                        normalized[role_key][region_key] = entries
            if normalized:
                logger.info("Loaded %s roles from interview question bank", len(normalized))
                return normalized
        except Exception as exc:  # pragma: no cover - defensive logging only
            logger.warning("Failed to load interview_questions.json: %s", exc)
    return DEFAULT_QUESTION_BANK


async def _generate_questions_with_model(
    role: str,
    region: str,
    desired_count: int,
    user_id: Optional[int] = None,
    db: Optional[AsyncSession] = None,
    already_generated: Optional[List[str]] = None,
) -> Optional[List[Dict[str, str]]]:
    """
    Generate interview questions via an AI model when configured.
    
    Uses RAG to retrieve relevant example questions and personalizes based on
    user's occupation, experience level, and key strengths from UserProfile.
    
    Args:
        already_generated: List of question texts already generated to avoid repetition
    """
    if not getattr(settings, "interview_ai_enabled", True):
        logger.info("Interview AI disabled via setting; skipping AI generation")
        return None
    if not settings.ollama_url:
        return None
    # Optional lightweight health probe, but do NOT short-circuit; slow machines may take time
    tags = []
    try:
        base = str(settings.ollama_url).rstrip("/")
        async with httpx.AsyncClient(timeout=httpx.Timeout(3.0, connect=1.0, read=2.0), trust_env=False) as client:
            resp = await client.get(f"{base}/api/tags")
            if resp.status_code < 400:
                payload = resp.json()
                tags = payload.get("models", []) if isinstance(payload, dict) else []
    except Exception:
        # Proceed anyway; we'll allow long timeouts on the real call
        pass

    # Ensure requested model is available
    model_name = settings.interview_generation_model or DEFAULT_GENERATION_MODEL
    try:
        available = any((m.get("name") == model_name or m.get("model") == model_name) for m in (tags or []))
    except Exception:
        available = None
    if available is False and getattr(settings, "interview_ai_required", False):
        logger.warning("Required Ollama model '%s' not listed yet; proceeding to call and wait for slow startup.", model_name)

    # Extract user context from UserProfile
    target_role = role
    experience_level = "intermediate"
    key_strengths = []
    
    if user_id and db:
        user_context = await _extract_user_context(user_id, db)
        target_role = user_context.get("target_role") or role
        experience_level = user_context.get("experience_level", "intermediate")
        key_strengths = user_context.get("key_strengths", [])
    
    # RAG: Retrieve relevant interview question examples
    relevant_examples = _retrieve_relevant_interview_examples(
        target_role=target_role,
        experience_level=experience_level,
        region=region,
        limit=3
    )
    
    examples_text = ""
    if relevant_examples:
        numbered_examples = "\n\n".join(f"{i+1}. {ex}" for i, ex in enumerate(relevant_examples))
        examples_text = f"""

STUDY THESE {len(relevant_examples)} HIGH-QUALITY INTERVIEW QUESTION EXAMPLES:
{numbered_examples}

Your questions should match this caliber—specific to the role and experience level, 
invite STAR responses, and focus on real scenarios the candidate would face.
"""
    
    strengths_text = ""
    if key_strengths:
        strengths_text = f"\n\nCandidate's key strengths to probe: {', '.join(key_strengths[:5])}"

    system_prompt = (
        "You are an interview coach creating behavioural interview prompts for cutting-edge product and engineering roles. "
        "Return JSON only with a top-level 'questions' array. Each item must contain 'question', 'topic', and 'suggested_time_seconds' (integer). "
        "Questions must invite STAR responses, emphasise measurable impact, and be tailored to the candidate's specific role and experience level. "
        "Reference modern themes like AI adoption, platform reliability, and inclusive collaboration where relevant."
    )
    # Add already-generated questions to avoid repetition
    already_generated_text = ""
    if already_generated:
        already_generated_text = "\n\nAlready asked questions (DO NOT repeat these topics or phrasings):\n"
        for i, q in enumerate(already_generated, 1):
            already_generated_text += f"{i}. {q}\n"
    
    user_prompt = (
        f"Candidate profile:\n"
        f"- Role: {target_role}\n"
        f"- Experience level: {experience_level}\n"
        f"- Region: {region}\n"
        f"- Desired count: {desired_count}\n"
        f"{strengths_text}\n"
        f"{examples_text}"
        f"{already_generated_text}\n\n"
        "Generate questions that:\n"
        "- Are under 40 words each\n"
        "- Avoid jargon and use clear language\n"
        "- Mix delivery, adaptability, leadership, metrics, and impact themes\n"
        f"- Are appropriate for {experience_level} level (not too easy, not too advanced)\n"
        "- Blend core fundamentals with current 2025 market dynamics\n"
        "- Invite specific examples and STAR framework responses\n"
        "- Cover DIFFERENT topics from any already-asked questions above"
    )

    base_url = str(settings.ollama_url).rstrip("/")

    # Prefer chat endpoint for better formatting compliance
    chat_payload = {
        "model": model_name,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        "format": "json",
        "stream": False,
    }

    # Tighter timeouts and fewer retries when AI is required to fail fast
    # Long timeouts to allow slow local generation
    timeout = httpx.Timeout(600.0, connect=10.0, read=600.0)
    max_attempts = 1
    data: Optional[Dict[str, object]] = None
    last_error: Optional[Exception] = None
    for attempt in range(1, max_attempts + 1):
        try:
            async with httpx.AsyncClient(timeout=timeout, trust_env=False) as client:
                # Try chat endpoint first
                response = await client.post(f"{base_url}/api/chat", json=chat_payload)
                if response.status_code >= 400:
                    # Fallback to generate endpoint
                    gen_payload = {
                        "model": model_name,
                        "prompt": f"System: {system_prompt}\n\n{user_prompt}",
                        "format": "json",
                        "stream": False,
                    }
                    response = await client.post(f"{base_url}/api/generate", json=gen_payload)
                response.raise_for_status()
                data = response.json()
                break
        except httpx.TimeoutException as exc:  # pragma: no cover - transient network issues
            last_error = exc
            logger.warning(
                "Interview question generation timed out (attempt %s/%s)",
                attempt,
                max_attempts,
            )
        except Exception as exc:  # pragma: no cover - defensive guard
            last_error = exc
            logger.warning(
                "Interview question generation failed (attempt %s/%s, %s): %s",
                attempt,
                max_attempts,
                exc.__class__.__name__,
                exc,
            )
        if attempt < max_attempts:
            await asyncio.sleep(1.0 * attempt)

    if data is None:
        if last_error:
            logger.warning(
                "Interview question generation failed after %s attempts (%s): %s",
                max_attempts,
                last_error.__class__.__name__,
                last_error,
            )
        return None

    # Extract content from either chat or generate
    raw_text = data.get("response") or data.get("message") or ""
    if isinstance(raw_text, dict):
        raw_text = raw_text.get("content", "")

    if isinstance(raw_text, str):
        raw_text = raw_text.strip()
    else:
        raw_text = ""

    if not raw_text:
        logger.warning("Model returned empty response for role=%s region=%s", role)
        return None

    parsed: Optional[dict] = None
    # Chat responses
    if isinstance(data.get("message"), dict) and isinstance(data["message"].get("content"), str):
        try:
            parsed = json.loads(data["message"]["content"])  # type: ignore[index]
        except Exception:
            parsed = None
    # Generate responses
    if parsed is None and isinstance(data.get("response"), dict):
        parsed = data["response"]  # type: ignore[index]
    else:
        try:
            parsed = json.loads(raw_text)
        except json.JSONDecodeError:
            start = raw_text.find("{")
            end = raw_text.rfind("}")
            if start == -1 or end == -1 or start >= end:
                logger.warning("Model response not JSON: %s", raw_text[:200])
                return None
            try:
                parsed = json.loads(raw_text[start : end + 1])
            except Exception:
                logger.warning("Unable to parse generated interview questions JSON")
                return None

    questions_payload = None
    if isinstance(parsed, dict):
        questions_payload = parsed.get("questions")
    if questions_payload is None and isinstance(parsed, dict):
        # Some models wrap the payload inside another key, e.g. {"content": {...}}
        inner = parsed.get("content")
        if isinstance(inner, dict):
            questions_payload = inner.get("questions")
        elif isinstance(inner, str):
            try:
                inner_json = json.loads(inner)
                if isinstance(inner_json, dict):
                    questions_payload = inner_json.get("questions")
            except Exception:
                pass
    if not isinstance(questions_payload, list):
        logger.warning("Generated payload missing 'questions' list: %s", str(parsed)[:200])
        return None

    normalized: List[Dict[str, str]] = []
    for entry in questions_payload:
        if not isinstance(entry, dict):
            continue
        cleaned = _normalize_entry(entry)
        if cleaned:
            normalized.append(cleaned)

    if not normalized:
        logger.warning("Model response had no usable interview questions")

    return normalized or None


QUESTION_BANK = _load_question_bank()


class InterviewRegistry:
    def __init__(self) -> None:
        self._sessions: Dict[str, InterviewSession] = {}

    async def _producer(self, session: InterviewSession, remaining: int, user_id: Optional[int], db: Optional[AsyncSession]):
        logger.info(f"Producer started for session {session.session_id}: generating {remaining} questions (Q2-Q{remaining+1})")
        generated_in_producer = []  # Track questions generated in this producer run
        try:
            question_number = len(session.questions) + 1
            while remaining > 0:
                # Pass already-generated questions to avoid repetition
                # Include both session.questions (Q1) AND questions we just generated in this producer
                already_generated = [q.question for q in session.questions] + [q.question for q in generated_in_producer]
                
                logger.info(f"Generating question Q{question_number} (remaining={remaining}, already_asked={len(already_generated)})")
                generated = await _generate_questions_with_model(
                    session.role,
                    session.region,
                    1,
                    user_id=user_id,
                    db=db,
                    already_generated=already_generated,
                )
                if not generated:
                    # If AI is required, bubble up on next get; else break
                    logger.warning(f"Failed to generate Q{question_number}, stopping producer")
                    break
                item = generated[0]
                q = InterviewQuestion(
                    id=f"q{question_number}",
                    question=item["question"],
                    topic=item.get("topic", "general"),
                    suggested_time_seconds=int(item.get("suggested_time_seconds", 120) or 120),
                )
                generated_in_producer.append(q)  # Track it locally
                await session._prefetch_queue.put(q)  # type: ignore[union-attr]
                logger.info(f"Q{question_number} generated and queued: '{q.question[:60]}...'")
                remaining -= 1
                question_number += 1
            logger.info(f"Producer completed for session {session.session_id}: {len(generated_in_producer)} questions generated")
        except Exception as e:
            logger.error(f"Producer error for session {session.session_id}: {e}", exc_info=True)
            # Leave queue empty; consumer can decide how long to wait

    async def create_session(
        self,
        role: str,
        region: str,
        user_id: Optional[int] = None,
        db: Optional[AsyncSession] = None,
    ) -> InterviewSession:
        """
        Create interview session with personalized questions.
        
        Uses user profile data (target role, experience level, key strengths)
        to generate highly relevant interview questions tailored to the user.
        
        Args:
            role: Job role/title
            region: Geographic region
            user_id: User ID for personalization (optional)
            db: Database session (required if user_id provided)
        """
        role_key = role.lower()
        region_key = region.lower()

        question_limit = getattr(settings, "interview_question_count", DEFAULT_QUESTION_COUNT)
        try:
            desired_count = int(question_limit)
        except (TypeError, ValueError):
            desired_count = DEFAULT_QUESTION_COUNT
        desired_count = max(desired_count, 1)

        # Generate the first question only (blocking, long timeout)
        first_batch = await _generate_questions_with_model(
            role_key,
            region_key,
            1,
            user_id=user_id,
            db=db,
        )
        if not first_batch:
            raise ValueError(
                "AI question generation is required but unavailable. Ensure Ollama is running and the model is pulled."
            )
        first_item = first_batch[0]
        q1 = InterviewQuestion(
            id="q1",
            question=first_item["question"],
            topic=first_item.get("topic", "general"),
            suggested_time_seconds=int(first_item.get("suggested_time_seconds", 120) or 120),
        )
        session = InterviewSession(
            session_id=str(uuid.uuid4()),
            role=role_key,
            region=region_key,
            questions=[q1],
        )
        session.total_questions = desired_count
        session._prefetch_queue = asyncio.Queue()
        remaining = max(desired_count - 1, 0)
        if remaining > 0:
            session._producer_task = asyncio.create_task(self._producer(session, remaining, user_id, db))
        self._sessions[session.session_id] = session
        return session

    def get_session(self, session_id: str) -> Optional[InterviewSession]:
        return self._sessions.get(session_id)

    async def get_next_question(self, session_id: str) -> Optional[InterviewQuestion]:
        session = self._sessions.get(session_id)
        if not session or not session._prefetch_queue:
            return None
        # Wait as long as needed; user requested patience on slow machines
        q = await session._prefetch_queue.get()
        # Assign next id and append to session list
        idx = len(session.questions) + 1
        q = InterviewQuestion(
            id=f"q{idx}",
            question=q.question,
            topic=q.topic,
            suggested_time_seconds=q.suggested_time_seconds,
        )
        session.questions.append(q)
        return q


registry = InterviewRegistry()


def evaluate_answer(answer: str, question: InterviewQuestion) -> InterviewFeedback:
    lowered = answer.lower()
    tokens = {token.strip() for token in lowered.split() if token.strip()}
    length_score = min(len(answer) / 400, 1.0)

    keywords = set()
    for related in SKILL_DICTIONARY.values():
        keywords.update(related)
    coverage = len(tokens.intersection(keywords)) / max(len(keywords), 1)
    coverage_score = min(coverage * 5, 1.0)

    structure_score = 0.3 if any(word in lowered for word in ["first", "second", "finally"]) else 0.1

    final_score = round((0.4 * length_score) + (0.4 * coverage_score) + (0.2 * structure_score), 3)
    strengths = ["Clear articulation"] if length_score > 0.6 else ["Concise response"]
    improvements = []
    if coverage_score < 0.4:
        improvements.append("Incorporate relevant technical keywords to demonstrate depth.")
    if length_score < 0.5:
        improvements.append("Provide more context and measurable outcomes.")
    if not improvements:
        improvements.append("Consider highlighting cross-functional collaboration.")

    feedback = [
        f"Response length adequacy: {length_score:.2f}",
        f"Keyword coverage: {coverage_score:.2f}",
        f"Structure cues detected: {'yes' if structure_score > 0.1 else 'limited'}",
    ]

    follow_up = None
    if final_score < 0.5:
        follow_up = "Can you share a specific metric that demonstrates impact?"

    return InterviewFeedback(score=final_score, feedback=feedback, strengths=strengths, improvements=improvements)


async def maybe_call_ollama(answer: str, question: InterviewQuestion) -> Optional[InterviewFeedback]:
    if not settings.ollama_url:
        return None
    base_url = str(settings.ollama_url).rstrip("/")
    # Pick a feedback-capable model: prefer a dedicated one if present, else reuse interview model
    feedback_model = "utopiahire-feedback"
    try:
        async with httpx.AsyncClient(timeout=httpx.Timeout(3.0, connect=1.0, read=2.0), trust_env=False) as client:
            tags = await client.get(f"{base_url}/api/tags")
            tags.raise_for_status()
            models = tags.json().get("models", []) if isinstance(tags.json(), dict) else []
            names = {m.get("name") or m.get("model") for m in models}
            if feedback_model not in names:
                # Fallback to configured interview or resume model
                feedback_model = (
                    (getattr(settings, "resume_review_model", None) or getattr(settings, "interview_generation_model", None) or DEFAULT_GENERATION_MODEL)
                )
    except Exception:
        feedback_model = getattr(settings, "interview_generation_model", None) or DEFAULT_GENERATION_MODEL

    payload = {
        "model": feedback_model,
        "messages": [
            {"role": "system", "content": "Provide concise interview feedback between 2-3 bullet points."},
            {"role": "user", "content": f"Question: {question.question}\nAnswer: {answer}"},
        ],
    }
    timeout = httpx.Timeout(30.0, connect=10.0, read=30.0)
    max_attempts = 3
    message = ""
    for attempt in range(1, max_attempts + 1):
        try:
            async with httpx.AsyncClient(timeout=timeout, trust_env=False) as client:
                response = await client.post(f"{base_url}/api/chat", json=payload)
                response.raise_for_status()
                data = response.json()
                message = data.get("message", {}).get("content", "")
                break
        except httpx.TimeoutException:  # pragma: no cover - transient network issues
            logger.warning(
                "Interview feedback generation timed out (attempt %s/%s)",
                attempt,
                max_attempts,
            )
        except Exception:  # pragma: no cover - network failures fallback
            if attempt == max_attempts:
                return None
        if attempt < max_attempts:
            await asyncio.sleep(1.0 * attempt)

    segments = [segment.strip("- ") for segment in message.split("\n") if segment.strip()]
    if not segments:
        return None
    strengths = segments[:1]
    improvements = segments[1:3]
    return InterviewFeedback(
        score=0.75,
        feedback=segments,
        strengths=strengths,
        improvements=improvements or ["Clarify the scenario and outcome."],
    )


async def evaluate_answer_async(answer: str, question: InterviewQuestion) -> InterviewFeedback:
    feedback = evaluate_answer(answer, question)
    ollama_feedback = await maybe_call_ollama(answer, question)
    if ollama_feedback:
        combined_feedback = feedback.feedback + ollama_feedback.feedback
        combined_strengths = list({*feedback.strengths, *(ollama_feedback.strengths or [])})
        combined_improvements = list({*feedback.improvements, *(ollama_feedback.improvements or [])})
        score = round((feedback.score + ollama_feedback.score) / 2, 3)
        return InterviewFeedback(
            score=score,
            feedback=combined_feedback,
            strengths=combined_strengths,
            improvements=combined_improvements,
        )
    return feedback
