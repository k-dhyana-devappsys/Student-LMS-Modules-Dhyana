"""Async Redis client with connection pooling."""
<<<<<<< HEAD
import logging

from collections.abc import AsyncGenerator
from typing import Optional
=======
>>>>>>> 3c40219 (chore: initial commit)

from redis.asyncio import ConnectionPool, Redis

from src.settings import settings

<<<<<<< HEAD
logger = logging.getLogger(__name__)

# --- Connection Pool ---
# max_connections: caps concurrent Redis connections (was typo 'max_connection' before)
# health_check_interval: auto-pings idle connections every 30s — prevents stale conn errors
#   in long-running FastAPI apps where a connection can sit idle and silently drop
# decode_responses: all responses come back as str, not bytes — no manual .decode() needed
_pool: Optional[ConnectionPool] = None

def _get_pool() -> ConnectionPool:
    global _pool
    if _pool is None:
        _pool = ConnectionPool.from_url(
             settings.REDIS_URL,
             decode_responses=True,
             max_connections = 20, # added by me helps in startup health check
             health_check_interval = 30, #missing
            )
        logger.info("Redis connection pool created. max_connections=20")
    return _pool

# --- FastAPI Dependency (yield-based) ---
# Why yield and not return?
#   - FastAPI treats `yield` deps as context managers — it runs cleanup (client.aclose)
#     after the request finishes, returning the connection cleanly to the pool.
#   - A plain `return` version has no cleanup hook → connections leak over time.
async def get_redis() -> AsyncGenerator[Redis, None]:  # type: ignore[type-arg]
    """
    FastAPI dependency: yields a Redis client per-request, closes it after.

    Usage:
        @router.get("/")
        async def endpoint(redis: Redis = Depends(get_redis)):
            await redis.get("key")
    """
    client: Redis = Redis(connection_pool=_get_pool())
    try:
        yield client
    finally:
        await client.aclose()


# --- Utility: bare Redis client (for use outside FastAPI request context) ---
# Used by decorators.py and startup health checks — not in a request lifecycle.
async def get_redis_client() -> Redis:  # type: ignore[type-arg]
    """
    Returns a Redis client for use outside of FastAPI dependency injection
    (e.g. caching decorators, background tasks, startup checks).

    Caller is responsible for calling .aclose() when done.
    """
    return Redis(connection_pool=_get_pool())


# --- Health Check (added by Dhyana — used in startup lifespan) ---
async def verify_connection() -> bool:
    """Ping Redis to verify connectivity. Safe to call at startup."""
    client: Optional[Redis] = None
    try:
        client = await get_redis_client()
        result: bool = await client.ping()
        logger.info("Redis ping successful.")
        return result
    except Exception as exc:
        logger.error("Redis connection failed: %s", exc)
        return False
    finally:
        # Always close — previous version had a leak here (no finally block)
        if client is not None:
            await client.aclose()
=======
pool = ConnectionPool.from_url(settings.REDIS_URL, decode_responses=True)


async def get_redis() -> Redis:  # type: ignore[type-arg]
    """Get an async Redis connection from the pool."""
    return Redis(connection_pool=pool)
>>>>>>> 3c40219 (chore: initial commit)
