"""
Database session management with async SQLAlchemy.

Database is optional -- when DATABASE_URL is not set, the engine and session
maker are None, and get_db() yields None.
"""

import logging
from collections.abc import AsyncGenerator
from typing import Annotated

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase

from app.config import settings

logger = logging.getLogger(__name__)


class Base(DeclarativeBase):
    """Base class for all SQLAlchemy models."""

    pass


# Conditionally create engine and session factory
if settings.database_enabled:
    engine = create_async_engine(
        settings.database_url,
        echo=settings.debug,
        pool_pre_ping=True,
        pool_size=5,
        max_overflow=10,
    )
    async_session_maker = async_sessionmaker(
        engine,
        class_=AsyncSession,
        expire_on_commit=False,
        autocommit=False,
        autoflush=False,
    )
else:
    engine = None
    async_session_maker = None


async def get_db() -> AsyncGenerator[AsyncSession | None, None]:
    """
    Dependency that provides an async database session.

    Yields None when database is not configured, allowing the app
    to run without a database.
    """
    if async_session_maker is None:
        yield None
        return

    async with async_session_maker() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


# Type alias for dependency injection
DbSession = Annotated[AsyncSession | None, Depends(get_db)]
