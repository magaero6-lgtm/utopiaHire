from __future__ import annotations

import time
from pathlib import Path
import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from sqlalchemy import text

from .api.router import api_router
from .core.config import get_settings
from .core.logging_config import setup_logging

settings = get_settings()

setup_logging(settings)
logger = logging.getLogger(__name__)

app = FastAPI(title=settings.app_name)


@app.on_event("startup")
async def startup_event() -> None:
    logger.info("Starting UtopiaHire backend")
    logger.info(f"Environment: {settings.environment}")
    logger.info(f"Database URL: {settings.database_url[:50]}...")  # Log first 50 chars only for security
    logger.info(f"Interview AI Required: {settings.interview_ai_required}")
    logger.info(f"Ollama URL: {settings.ollama_url}")
    app.state.start_time = time.time()
    
    # Test database connection
    try:
        from .db.session import async_engine
        async with async_engine.begin() as conn:
            await conn.execute(text("SELECT 1"))
        logger.info("Database connection successful")
    except Exception as e:
        logger.error(f"Database connection failed: {e}")
        logger.warning("Application starting but database may not be accessible")

origins = list(settings.allowed_hosts)
if settings.cors_origins:
    origins.extend([origin.strip() for origin in settings.cors_origins.split(",") if origin.strip()])

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router)

# Mount static files for avatars
uploads_dir = Path("uploads")
# Ensure the uploads directory exists so avatars can be served immediately after upload.
uploads_dir.mkdir(parents=True, exist_ok=True)
app.mount("/uploads", StaticFiles(directory=str(uploads_dir)), name="uploads")
