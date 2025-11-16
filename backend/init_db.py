#!/usr/bin/env python3
"""Initialize the database by creating all tables."""

import asyncio
from pathlib import Path
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker

from app.db.base_class import Base
from app.db.base import *  # Import all models
from app.core.config import get_settings


async def init_db():
    """Create all database tables."""
    # Use the same database URL as the app
    settings = get_settings()
    database_url = settings.database_url
    
    engine = create_async_engine(
        database_url,
        echo=True,
        future=True,
    )
    
    # Create all tables
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    await engine.dispose()
    print("\n✅ Database initialized successfully!")


if __name__ == "__main__":
    asyncio.run(init_db())
