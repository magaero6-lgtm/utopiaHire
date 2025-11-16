from __future__ import annotations

import platform
import time

from fastapi import APIRouter, Request

from ..core.config import get_settings
from ..schemas.auth import HealthResponse

router = APIRouter(tags=["health"])
settings = get_settings()


@router.get("/health", response_model=HealthResponse)
async def health_check(request: Request) -> HealthResponse:
    uptime_seconds = time.time() - request.app.state.start_time
    device = "cpu"
    try:
        import torch  # type: ignore

        if torch.cuda.is_available():  # pragma: no cover - depends on environment
            device = "gpu"
    except Exception:  # pragma: no cover
        device = "cpu"

    return HealthResponse(status="healthy", version="1.0.0", uptime_seconds=uptime_seconds, device=device)
