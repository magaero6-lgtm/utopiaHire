from __future__ import annotations

from contextlib import contextmanager
from typing import AsyncGenerator, Generator

from sqlalchemy import create_engine
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import Session, sessionmaker

from ..core.config import get_settings

settings = get_settings()

def _build_engine(url: str):
    if url.startswith("sqlite") and "+aiosqlite" not in url:
        url = url.replace("sqlite://", "sqlite+aiosqlite://")
    if url.startswith("postgresql") and "+asyncpg" not in url:
        url = url.replace("postgresql://", "postgresql+asyncpg://", 1)
    
    # Configure connection pool and timeouts based on database type
    engine_kwargs = {
        "future": True,
        "echo": False,
        "pool_pre_ping": True,
        "pool_recycle": 1800,
    }
    
    if "postgresql" in url:
        # PostgreSQL with asyncpg - add connection timeout
        engine_kwargs.update({
            "connect_args": {
                "timeout": 10,  # Connection timeout in seconds
                "command_timeout": 30,  # Query timeout in seconds
            },
            "pool_size": 5,
            "max_overflow": 10,
        })
    elif "sqlite" in url:
        # SQLite - simpler configuration
        engine_kwargs.update({
            "pool_size": 5,
            "max_overflow": 10,
            "connect_args": {"check_same_thread": False},
        })
    
    return create_async_engine(url, **engine_kwargs)

async_engine = _build_engine(settings.database_url)
AsyncSessionLocal = async_sessionmaker(async_engine, expire_on_commit=False, class_=AsyncSession)

sync_engine = None
SessionLocal = None

if settings.database_url.startswith("sqlite"):
    sync_url = settings.database_url.replace("+aiosqlite", "")
    sync_engine = create_engine(
        sync_url,
        future=True,
        pool_pre_ping=True,
        pool_recycle=1800,
    )
    SessionLocal = sessionmaker(bind=sync_engine, autoflush=False, autocommit=False)
elif settings.database_url.startswith("postgresql"):
    sync_url = settings.database_url.replace("+asyncpg", "", 1)
    sync_engine = create_engine(
        sync_url,
        future=True,
        pool_pre_ping=True,
        pool_recycle=1800,
    )
    SessionLocal = sessionmaker(bind=sync_engine, autoflush=False, autocommit=False)


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    async with AsyncSessionLocal() as session:
        yield session


@contextmanager
def get_sync_db() -> Generator[Session, None, None]:
    if SessionLocal is None:
        raise RuntimeError("Synchronous DB session not configured")
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()
