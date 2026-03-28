<<<<<<< HEAD


"""SQLAlchemy base model with common columns."""

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker
from src.infra.database.engine import engine

async_session_factory = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
)
=======
"""Async session factory for request-scoped DB sessions."""

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from src.infra.database.engine import get_engine

_session_factory: async_sessionmaker[AsyncSession] | None = None

def get_session_factory() -> async_sessionmaker[AsyncSession]:
    """Lazy initialize session factory."""
    global _session_factory

    if _session_factory is None:
        engine = get_engine()
        _session_factory = async_sessionmaker(
            bind=engine,
            class_=AsyncSession,
            expire_on_commit=False,
        )

    return _session_factory

>>>>>>> 3c40219 (chore: initial commit)
