from __future__ import annotations

from pathlib import Path
import sys
from typing import Optional
from fastapi import APIRouter, HTTPException
import httpx

from ..core.config import get_settings
from ..schemas.ai import AIIndexResponse, AIAnswerRequest, AIAnswerResponse, AIHealthResponse

router = APIRouter(prefix="/ai", tags=["ai"])


def _index_dir() -> Path:
    # Place index under project root ai/index
    return Path("ai/index").resolve()


def _ensure_ai_in_path() -> None:
    root: Optional[str] = None
    # Try to locate repository root containing 'ai' directory
    for candidate in [Path.cwd(), Path.cwd().parent, Path(__file__).resolve().parents[4]]:
        try:
            if (candidate / "ai").exists():
                root = str(candidate)
                break
        except Exception:
            continue
    if root and root not in sys.path:
        sys.path.append(root)


@router.get("/health", response_model=AIHealthResponse)
def ai_health() -> AIHealthResponse:
    """Report AI availability and model presence to surface issues in the UI."""
    settings = get_settings()
    ai_enabled = getattr(settings, "interview_ai_enabled", True)
    ai_required = getattr(settings, "interview_ai_required", False)
    url = str(settings.ollama_url).rstrip("/") if settings.ollama_url else None
    model = getattr(settings, "interview_generation_model", None) or "llama3.1:8b"

    if not ai_enabled:
        return AIHealthResponse(
            available=False,
            url=url,
            version=None,
            model=model,
            model_present=None,
            ai_enabled=ai_enabled,
            ai_required=ai_required,
            error="Interview AI disabled via settings",
        )

    if not url:
        return AIHealthResponse(
            available=False,
            url=None,
            version=None,
            model=model,
            model_present=None,
            ai_enabled=ai_enabled,
            ai_required=ai_required,
            error="OLLAMA_URL not configured",
        )

    version = None
    model_present = None
    try:
        with httpx.Client(timeout=httpx.Timeout(3.0, connect=1.0, read=2.0), trust_env=False) as client:
            try:
                v = client.get(f"{url}/api/version")
                if v.status_code < 400:
                    version = v.json().get("version") if isinstance(v.json(), dict) else None
            except Exception:
                pass

            tags = client.get(f"{url}/api/tags")
            tags.raise_for_status()
            payload = tags.json()
            models = payload.get("models", []) if isinstance(payload, dict) else []
            names = {(m.get("name") or m.get("model")) for m in models}
            model_present = model in names

        return AIHealthResponse(
            available=True,
            url=url,
            version=version,
            model=model,
            has_model=model_present,
            ai_enabled=ai_enabled,
            ai_required=ai_required,
            error=None,
        )
    except Exception as e:
        return AIHealthResponse(
            available=False,
            url=url,
            version=version,
            model=model,
            has_model=model_present,
            ai_enabled=ai_enabled,
            ai_required=ai_required,
            error=str(e),
        )


@router.post("/index", response_model=AIIndexResponse)
def ai_build_index() -> AIIndexResponse:
    _ensure_ai_in_path()
    try:
        from ai.pipelines.retrieval import build_index  # type: ignore
        from ai.settings import AISettings  # type: ignore
    except Exception as e2:  # pragma: no cover
        raise HTTPException(status_code=500, detail=f"AI modules unavailable: {e2}")

    try:
        count = build_index(_index_dir(), AISettings.load("ai/.env.ai"))
        return AIIndexResponse(count=count)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Indexing failed: {e}")


@router.post("/answer", response_model=AIAnswerResponse)
def ai_answer(body: AIAnswerRequest) -> AIAnswerResponse:
    _ensure_ai_in_path()
    try:
        from ai.pipelines.answer import answer_query  # type: ignore
        from ai.settings import AISettings  # type: ignore
    except Exception as e2:  # pragma: no cover
        raise HTTPException(status_code=500, detail=f"AI modules unavailable: {e2}")

    try:
        out = answer_query(_index_dir(), query=body.query, top_k=body.top_k, settings=AISettings.load("ai/.env.ai"))
        return AIAnswerResponse(**out)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Answering failed: {e}")
