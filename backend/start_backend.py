from __future__ import annotations

from app.core.config import get_settings
import uvicorn


if __name__ == "__main__":
    settings = get_settings()
    uvicorn.run(
        "app.main:app",
        host=settings.host,
        port=settings.port,
        log_level=settings.log_level.lower(),
        http="h11",
        reload=settings.debug,
    )
