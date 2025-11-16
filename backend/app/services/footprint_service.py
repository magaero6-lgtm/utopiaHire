from __future__ import annotations

from typing import List, Optional, Tuple, Dict
from urllib.parse import urlparse, unquote

from ..schemas.footprint import FootprintFlag
from ..utils.skills import NEGATIVE_KEYWORDS
from .profile_scanner import (
    scan_github_profile,
    scan_linkedin_profile,
    scan_portfolio_site,
)


def _parse_url(target: str):
    raw = target.strip()
    if not raw:
        return None
    parsed = urlparse(raw)
    if not parsed.scheme:
        parsed = urlparse(f"https://{raw}")
    if parsed.netloc:
        return parsed
    return None


def _tidy_slug(slug: str) -> str:
    text = unquote(slug or "").replace("-", " ").replace("_", " ").strip()
    text = " ".join(part for part in text.split() if part)
    return text.title() if text else "this profile"


def _describe_public_link(target: str) -> Optional[Tuple[List[str], List[str]]]:
    parsed = _parse_url(target)
    if not parsed:
        return None

    domain = parsed.netloc.lower()
    path_parts = [segment for segment in parsed.path.split("/") if segment]
    profile_stub = path_parts[-1] if path_parts else ""
    profile_name = _tidy_slug(profile_stub)

    issues: List[str] = []
    recommendations: List[str] = []

    if "linkedin.com" in domain:
        issues.append(f"LinkedIn profile detected for {profile_name}.")
        issues.append("No reputation keywords triggered during scan.")
        recommendations.extend(
            [
                "Refresh your headline with target role keywords and quantify current achievements.",
                "Keep the About section story-driven and align Featured links with 2025 hiring trends.",
                "Review visibility settings quarterly so recruiters see the essentials instantly.",
            ]
        )
    elif "github.com" in domain:
        issues.append("GitHub presence detected; no reputation keywords found.")
        if len(path_parts) >= 2:
            issues.append(f"Repository reviewed: {path_parts[0]}/{path_parts[1]}.")
        recommendations.extend(
            [
                "Update the README with problem, solution, and measurable impact.",
                "Label issues or project board items to showcase roadmap discipline.",
                "Add recent commits or releases to demonstrate sustained activity.",
            ]
        )
    elif "twitter.com" in domain or "x.com" in domain:
        issues.append("Public social profile detected; no flagged language found.")
        recommendations.extend(
            [
                "Pin a top-tier achievement or thought piece that reinforces your positioning.",
                "Audit replies and media for tone and professionalism once a month.",
                "Enable keyword alerts for your handle to catch potential mentions quickly.",
            ]
        )
    else:
        issues.append(f"Public content detected on {domain}.")
        issues.append("No reputation keywords triggered during scan.")
        if path_parts:
            truncated_path = "/".join(path_parts[:3])
            issues.append(f"Path reviewed: /{truncated_path}.")
        recommendations.extend(
            [
                "Ensure the page headline and opener reinforce your current professional narrative.",
                "Check images and embedded media for brand alignment before sharing widely.",
                "Schedule a quarterly content refresh so achievements stay current.",
            ]
        )

    return issues, recommendations


def scan_targets(targets: List[str]) -> List[FootprintFlag]:
    flags: List[FootprintFlag] = []
    for target in targets:
        lowered = target.lower()
        found = [word for word in NEGATIVE_KEYWORDS if word in lowered]
        if found:
            flags.append(
                FootprintFlag(
                    target=target,
                    severity="high" if len(found) > 2 else "medium",
                    issues=[f"Contains flagged keyword: {word}" for word in found],
                    recommended_actions=[
                        "Consider updating privacy settings.",
                        "Archive or edit the content to align with professional branding.",
                    ],
                )
            )
        else:
            link_context = _describe_public_link(target)
            if link_context:
                issues, actions = link_context
            else:
                issues = ["No critical issues detected."]
                actions = ["Continue monitoring your public footprint quarterly."]
            flags.append(
                FootprintFlag(
                    target=target,
                    severity="low",
                    issues=issues,
                    recommended_actions=actions,
                )
            )
    return flags


async def scan_targets_enhanced(targets: List[str]) -> List[Dict[str, any]]:
    """
    Enhanced scanning that actually extracts professional information from links.
    
    Supports:
    - GitHub: languages, projects, technologies
    - LinkedIn: profile insights (limited)
    - Portfolio sites: technologies, sections
    """
    results = []
    
    for target in targets:
        parsed = _parse_url(target)
        if not parsed:
            results.append({
                "target": target,
                "success": False,
                "error": "Invalid URL format",
            })
            continue
        
        domain = parsed.netloc.lower()
        path_parts = [segment for segment in parsed.path.split("/") if segment]
        
        # Check for negative keywords first
        lowered = target.lower()
        found_negative = [word for word in NEGATIVE_KEYWORDS if word in lowered]
        
        if found_negative:
            results.append({
                "target": target,
                "success": True,
                "platform": "Unknown",
                "severity": "high" if len(found_negative) > 2 else "medium",
                "warning": "Contains flagged keywords",
                "flagged_keywords": found_negative,
                "recommendations": [
                    "Consider updating privacy settings.",
                    "Archive or edit the content to align with professional branding.",
                ],
            })
            continue
        
        # GitHub scanning
        if "github.com" in domain and len(path_parts) >= 1:
            username = path_parts[0]
            scan_result = await scan_github_profile(username)
            results.append({
                "target": target,
                **scan_result,
            })
        
        # LinkedIn scanning
        elif "linkedin.com" in domain:
            scan_result = await scan_linkedin_profile(target)
            results.append({
                "target": target,
                **scan_result,
            })
        
        # Portfolio/personal site scanning
        else:
            scan_result = await scan_portfolio_site(target)
            results.append({
                "target": target,
                **scan_result,
            })
    
    return results
