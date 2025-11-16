from __future__ import annotations

import re
import textwrap
from typing import Any, Dict, List, Optional, Sequence, Tuple

from ...utils.skills import POSITIVE_TRAITS, SKILL_DICTIONARY
from .constants import RESUME_STYLE_PRESETS

CONTACT_TOKENS = {
    "linkedin",
    "github",
    "portfolio",
    "email",
    "phone",
    "website",
    "contact",
    "address",
}

MONTH_NAMES = {
    "january",
    "february",
    "march",
    "april",
    "may",
    "june",
    "july",
    "august",
    "september",
    "october",
    "november",
    "december",
}


def normalize_tokens(text: str) -> List[str]:
    return [token.strip().lower() for token in text.split() if token.strip()]


def merge_unique(items: List[str], extras: Sequence[str], limit: Optional[int] = None) -> List[str]:
    seen = {item.strip() for item in items if item}
    for extra in extras:
        cleaned = str(extra).strip()
        if not cleaned or cleaned in seen:
            continue
        items.append(cleaned)
        seen.add(cleaned)
        if limit and len(items) >= limit:
            break
    return items


def as_list(value: Any) -> List[str]:
    if isinstance(value, list):
        return [str(item).strip() for item in value if isinstance(item, (str, bytes)) and str(item).strip()]
    if isinstance(value, (str, bytes)):
        text = str(value).strip()
        return [text] if text else []
    return []


def find_term_in_text(lowered_text: str, term: str) -> bool:
    if not term:
        return False
    pattern = r"\b" + re.escape(term.lower()) + r"\b"
    return re.search(pattern, lowered_text) is not None


def detect_skills(text: str) -> Tuple[List[str], List[str]]:
    lowered = text.lower()
    detected: List[str] = []
    suggestions: List[str] = []

    for core_skill, related in SKILL_DICTIONARY.items():
        search_terms = [core_skill, *related]
        if any(find_term_in_text(lowered, term) for term in search_terms):
            if core_skill not in detected:
                detected.append(core_skill)
        else:
            suggestions.append(core_skill)

    return detected, suggestions


def rank_detected_skills(text: str, detected: Sequence[str]) -> List[str]:
    if not detected:
        return []

    lowered = text.lower()
    counts: Dict[str, int] = {}
    for skill in detected:
        skill_key = skill.lower()
        pattern = r"\b" + re.escape(skill_key) + r"\b"
        matches = re.findall(pattern, lowered)
        counts[skill] = len(matches) or 1

    unique_detected = list(dict.fromkeys(detected))
    return sorted(unique_detected, key=lambda skill: counts.get(skill, 0), reverse=True)


def score_resume(text: str, detected_skills: Sequence[str]) -> float:
    length_score = min(len(text) / 2000, 1.0)
    skill_score = min(len(detected_skills) / max(len(SKILL_DICTIONARY), 1), 1.0)
    structure_score = 0.5 if any(trait in text.lower() for trait in POSITIVE_TRAITS) else 0.2
    return round((0.5 * skill_score) + (0.3 * length_score) + (0.2 * structure_score), 3)


def extract_sections(text: str) -> Tuple[List[str], List[str]]:
    section_keywords = [
        "summary",
        "experience",
        "education",
        "skills",
        "projects",
        "certifications",
        "achievements",
        "awards",
        "volunteer",
        "publications",
    ]
    lowered = text.lower()
    present = [section for section in section_keywords if section in lowered]
    missing = [section for section in section_keywords if section not in lowered]
    return present, missing


def has_metrics(text: str) -> bool:
    lowered = text.lower()
    if not re.search(r"\d", lowered):
        return False

    metric_cues = {
        "%",
        "$",
        "users",
        "customers",
        "clients",
        "revenue",
        "growth",
        "downloads",
        "conversions",
        "latency",
        "requests",
        "transactions",
        "teams",
        "people",
        "projects",
        "servers",
        "pipelines",
        "adoption",
        "traffic",
        "bugs",
        "defects",
        "tickets",
        "roi",
    }

    if any(cue in lowered for cue in metric_cues):
        return True

    return bool(re.search(r"\d+(k|m|million|billion)\b", lowered))


def has_bullets(text: str) -> bool:
    return any(symbol in text for symbol in ("- ", "•", "* "))


def truncate_highlight(line: str) -> str:
    snippet = line.strip().replace("•", "").replace("- ", "").replace("\x015", " ")
    snippet = re.sub(r"\s+", " ", snippet)
    return snippet if len(snippet) <= 160 else f"{snippet[:157]}..."


def looks_like_contact(line: str) -> bool:
    sanitized = line.replace("•", " ").strip()
    lower = sanitized.lower()
    tokens = [token.strip(",.:/-") for token in sanitized.split()]
    if any(token in lower for token in CONTACT_TOKENS):
        return True
    if re.search(r"\b\d{3}[)\s.-]?\d{3}[\s.-]?\d{4}\b", lower):
        return True
    if re.search(r"\b[a-z0-9._%+-]+@[a-z0-9.-]+\.[a-z]{2,}\b", lower):
        return True
    token_set = {token.lower() for token in tokens if token}
    if MONTH_NAMES.intersection(token_set) and re.search(r"\b\d{4}\b", lower):
        return True
    if len(tokens) <= 3 and sanitized.replace('/', '').replace('-', '').isupper():
        return True
    return False


def extract_positive_highlights(text: str, detected_skills: Sequence[str]) -> List[str]:
    keywords = {
        "led",
        "launched",
        "built",
        "shipped",
        "designed",
        "architected",
        "migrated",
        "reduced",
        "improved",
        "increased",
        "grew",
        "scaled",
        "award",
        "certified",
        "promotion",
        "mentored",
    }
    highlights: List[str] = []
    for raw_line in text.splitlines():
        sanitized = raw_line.replace("•", " ").strip()
        if not sanitized or len(sanitized.split()) < 4:
            continue
        if looks_like_contact(sanitized):
            continue

        lower = sanitized.lower()
        if any(keyword in lower for keyword in keywords) or has_metrics(sanitized):
            highlights.append(truncate_highlight(sanitized))
        if len(highlights) >= 6:
            break

    if not highlights and detected_skills:
        highlights.append(
            f"Notable strengths called out: {', '.join(detected_skills[:5])}."
        )

    return highlights


def derive_risk_flags(
    text: str,
    missing_sections: Sequence[str],
    missing_skills: Sequence[str],
) -> List[str]:
    flags: List[str] = []
    line_count = sum(1 for line in text.splitlines() if line.strip())

    if missing_sections:
        flags.append(f"Resume is missing dedicated sections for {', '.join(missing_sections[:4])}.")

    priority_skill_focus = {
        "python",
        "javascript",
        "cloud",
        "data",
        "ai",
        "ml",
        "security",
        "leadership",
        "product management",
    }
    skill_gaps = [skill for skill in missing_skills if skill in priority_skill_focus]
    if skill_gaps:
        flags.append(
            f"Show tangible stories demonstrating {', '.join(skill_gaps[:4])}; hiring managers look for clear impact."
        )

    if line_count < 12:
        flags.append("Resume appears brief—consider expanding experience entries with more detail.")

    if not has_metrics(text):
        flags.append("No quantitative metrics detected; add numbers to show scale and impact.")

    lowered = text.lower()
    if "unemployed" in lowered or "seeking" in lowered:
        flags.append("Career summary focuses on job seeking rather than achievements—reframe to highlight outcomes.")

    return flags[:6]


def safe_str(value: Any) -> Optional[str]:
    if value is None:
        return None
    text_value = str(value).strip()
    return text_value or None


def normalize_sections(value: Any) -> List[Dict[str, Any]]:
    if isinstance(value, dict):
        value = [value]
    if not isinstance(value, list):
        return []

    sections: List[Dict[str, Any]] = []
    for item in value:
        if isinstance(item, dict):
            title = safe_str(item.get("title") or item.get("name")) or ""
            raw_items = item.get("items") or item.get("bullets") or item.get("points")
            items = as_list(raw_items)
            if items:
                sections.append({"title": title, "items": items})
        elif isinstance(item, str) and item.strip():
            sections.append({"title": "", "items": [item.strip()]})

    return sections


def normalize_experience(value: Any) -> List[Dict[str, Any]]:
    if isinstance(value, dict):
        value = [value]
    if not isinstance(value, list):
        return []

    experiences: List[Dict[str, Any]] = []
    for item in value:
        if isinstance(item, dict):
            role = safe_str(item.get("role") or item.get("title")) or ""
            company = safe_str(item.get("company") or item.get("organization"))
            location = safe_str(item.get("location") or item.get("city"))
            dates = safe_str(item.get("dates") or item.get("tenure"))
            bullets = as_list(item.get("bullets") or item.get("achievements") or item.get("items"))
            experiences.append(
                {
                    "role": role,
                    "company": company,
                    "location": location,
                    "dates": dates,
                    "bullets": bullets,
                }
            )
        elif isinstance(item, str) and item.strip():
            experiences.append({"role": item.strip(), "bullets": []})

    return experiences


def normalize_ai_resume_payload(data: Any) -> Any:
    if isinstance(data, dict):
        normalized: Dict[str, Any] = {}
        for key, value in data.items():
            snake = re.sub(r"([A-Z])", r"_\1", str(key)).lower()
            snake = snake.replace("__", "_").strip("_")
            normalized[snake] = normalize_ai_resume_payload(value)
        return normalized
    if isinstance(data, list):
        return [normalize_ai_resume_payload(item) for item in data]
    return data


def generate_improvement_tips(missing_skills: Sequence[str], text: str) -> List[str]:
    lowered = text.lower()
    _, missing_sections = extract_sections(text)
    tips: List[str] = []

    if missing_skills:
        top_missing = ", ".join(missing_skills[:5])
        tips.append(
            f"Surface concrete accomplishments that demonstrate {top_missing}; cite tools, scale, and impact."
        )

    if "skills" not in lowered:
        tips.append("Add a Skills section grouped by languages, frameworks, and tooling so recruiters can scan quickly.")

    if missing_sections:
        priority_sections = ", ".join(missing_sections[:3])
        tips.append(f"Introduce dedicated sections for {priority_sections} to round out the narrative.")

    if len(text) < 1500:
        tips.append("Expand on key roles with 2-3 bullet points each, including team size, stack, and measurable results.")

    if not has_metrics(text):
        tips.append("Quantify outcomes (revenue, latency, adoption %, etc.) so impact stands out.")

    if not has_bullets(text):
        tips.append("Convert dense paragraphs into bullet lists starting with action verbs.")

    if not tips:
        tips.append("Maintain the current structure and keep examples results-driven.")

    return tips[:6]


def truncate_words(text: str, max_words: int) -> str:
    words = text.split()
    if len(words) <= max_words:
        return text
    return " ".join(words[:max_words]) + "…"


def clean_bullet_text(text: str, max_words: int = 28) -> Optional[str]:
    cleaned = " ".join(text.replace("•", " ").replace("-  ", " ").split())
    if not cleaned:
        return None
    return truncate_words(cleaned, max_words)


def trim_bullets(items: Sequence[str], limit: int = 5) -> List[str]:
    trimmed: List[str] = []
    for raw in items:
        cleaned = clean_bullet_text(str(raw))
        if not cleaned or cleaned in trimmed:
            continue
        trimmed.append(cleaned)
        if len(trimmed) >= limit:
            break
    return trimmed


def extract_bullet_lines(text: str, max_items: int = 20) -> List[str]:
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


def extract_roles(text: str, max_items: int = 8) -> List[str]:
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


def resolve_resume_style(style: str) -> Dict[str, Any]:
    style_key = style.lower().strip() if style else "global"
    return RESUME_STYLE_PRESETS.get(style_key, RESUME_STYLE_PRESETS["global"])


def compose_resume_context(
    text: str,
    detected_skills: Sequence[str],
    style: str,
) -> Dict[str, Any]:
    normalized = " ".join(text.split())
    summary_snippet = textwrap.shorten(normalized, width=420, placeholder="…") if normalized else ""
    present_sections, missing_sections = extract_sections(text)
    highlights = extract_positive_highlights(text, detected_skills)[:8]
    original_bullets = extract_bullet_lines(text, max_items=18)
    roles = extract_roles(text)
    style_info = resolve_resume_style(style)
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
        "metrics_present": has_metrics(text),
        "original_bullets": original_bullets,
        "roles": roles,
        "style": style,
        "style_prompt": style_info.get("prompt", ""),
        "style_label": style_info.get("label", style.title()),
        "style_regions": style_info.get("regions", []),
    }


def rewrite_summary(text: str, detected_skills: Sequence[str]) -> str:
    intro = "Impact-focused professional"
    if detected_skills:
        intro += f" with strengths in {', '.join(detected_skills[:4])}"
    intro += "."
    return (
        f"{intro} Demonstrated ability to deliver measurable outcomes, collaborate across teams, "
        "and adapt solutions to emerging market constraints."
    )


__all__ = [
    "CONTACT_TOKENS",
    "MONTH_NAMES",
    "as_list",
    "clean_bullet_text",
    "compose_resume_context",
    "detect_skills",
    "derive_risk_flags",
    "extract_bullet_lines",
    "extract_positive_highlights",
    "extract_roles",
    "extract_sections",
    "find_term_in_text",
    "generate_improvement_tips",
    "has_bullets",
    "has_metrics",
    "looks_like_contact",
    "merge_unique",
    "normalize_ai_resume_payload",
    "normalize_experience",
    "normalize_sections",
    "normalize_tokens",
    "rank_detected_skills",
    "resolve_resume_style",
    "rewrite_summary",
    "safe_str",
    "score_resume",
    "trim_bullets",
    "truncate_highlight",
    "truncate_words",
]
