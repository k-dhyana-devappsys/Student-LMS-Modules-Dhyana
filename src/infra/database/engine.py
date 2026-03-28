"""Async SQLAlchemy engine factory."""

<<<<<<< HEAD

from sqlalchemy.ext.asyncio import AsyncEngine, create_async_engine
from src.settings import settings

def create_engine() -> AsyncEngine:
    """Create async engine with connection pool tuning."""
    return create_async_engine(
        settings.DATABASE_URL,
        pool_size=settings.DATABASE_POOL_SIZE,
        max_overflow=settings.DATABASE_MAX_OVERFLOW,
        pool_timeout=settings.DATABASE_POOL_TIMEOUT,
        # recycle connections every 60 minutes can be 1800 if need for 30minutes
        pool_recycle=3600,
        echo=settings.DATABASE_ECHO,
        pool_pre_ping=True,
    )
    

engine = create_engine()
=======
from sqlalchemy.ext.asyncio import AsyncEngine, create_async_engine
from src.settings import settings

engine: AsyncEngine | None = None

def init_engine() -> AsyncEngine:
    """Create async engine with connection pool tuning."""
    global engine
    if engine is None:
        engine = create_async_engine(
            settings.DATABASE_URL,
            pool_size=settings.DATABASE_POOL_SIZE,
            max_overflow=settings.DATABASE_MAX_OVERFLOW,
            pool_timeout=30,
            pool_recycle=1800,
            pool_pre_ping=True,
            echo=settings.DEBUG or settings.DATABASE_ECHO,
        )
    return engine

def get_engine() -> AsyncEngine:
    if engine is None:
        init_engine()
    return engine
>>>>>>> 3c40219 (chore: initial commit)
