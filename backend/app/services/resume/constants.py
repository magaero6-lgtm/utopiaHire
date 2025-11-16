from __future__ import annotations

from typing import Any, Dict

DEFAULT_RESUME_TEMPLATE = "enhanced_resume.html"

RESUME_STYLE_PRESETS: Dict[str, Dict[str, Any]] = {
    "global": {
        "label": "Global Modern",
        "prompt": "One-page modern layout, concise bullets, global hiring norms.",
        "regions": ["global"],
    },
    "us_tech": {
        "label": "US Tech",
        "prompt": "Impact-first bullets, recent experience at top, omit personal identifiers, no photo.",
        "regions": ["us", "canada"],
    },
    "eu_classic": {
        "label": "EU Classic",
        "prompt": "Two-column optional, include languages, certifications, and GDPR-friendly contact details.",
        "regions": ["eu"],
    },
    "apac_grad": {
        "label": "APAC Graduate",
        "prompt": "Academic achievements, coursework, and skills emphasis; allow concise personal statement.",
        "regions": ["asia"],
    },
    "creative": {
        "label": "Creative Portfolio",
        "prompt": "Story-driven narrative, highlight projects, include links and tools prominently.",
        "regions": ["global"],
    },
}

RESUME_STYLE_THEMES: Dict[str, Dict[str, str]] = {
    "global": {
        "accent": "#2563eb",
        "accent_soft": "#dbeafe",
        "text_main": "#0f172a",
        "text_muted": "#475569",
        "bg_panel": "#ffffff",
    },
    "us_tech": {
        "accent": "#7c3aed",
        "accent_soft": "#ede9fe",
        "text_main": "#0f172a",
        "text_muted": "#475569",
        "bg_panel": "#ffffff",
    },
    "eu_classic": {
        "accent": "#0ea5e9",
        "accent_soft": "#e0f2fe",
        "text_main": "#0f172a",
        "text_muted": "#334155",
        "bg_panel": "#ffffff",
    },
    "apac_grad": {
        "accent": "#14b8a6",
        "accent_soft": "#ccfbf1",
        "text_main": "#0f172a",
        "text_muted": "#475569",
        "bg_panel": "#ffffff",
    },
    "creative": {
        "accent": "#f97316",
        "accent_soft": "#ffedd5",
        "text_main": "#111827",
        "text_muted": "#4b5563",
        "bg_panel": "#ffffff",
    },
}
