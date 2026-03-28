"""Caching decorators backed by Redis."""
<<<<<<< HEAD
import logging
=======
>>>>>>> 3c40219 (chore: initial commit)

import functools
import hashlib
import json
from collections.abc import Callable
from typing import Any

<<<<<<< HEAD
from src.shared.cache.redis_client import get_redis_client

logger = logging.getLogger(__name__)

# Sentinel: differentiates "cached value is None" from "cache miss"
# Why needed?
#   Redis .get() returns None on a miss.
#   If your function legitimately returns None and we cache it as "null" (JSON),
#   the check `if cached_value:` would be falsy for the string "null" in some edge cases.
#   Using a sentinel JSON structure {"__cached__": True, "value": ...} is unambiguous.
_CACHE_HIT_KEY = "__cached__"



def _build_cache_key(prefix: str, func_name: str, args: tuple, kwargs: dict) -> str:
    """
    Build a deterministic cache key from function identity + call arguments.

    Why not str(args)?
      str(args) uses object __repr__, which can be non-deterministic for custom classes
      (e.g., SQLAlchemy models, dataclasses without __repr__). Using JSON with sorted
      keys gives a stable, reproducible hash regardless of dict insertion order.

    Format: "<prefix_or_funcname>:<16-char sha256 of args>"
    """
    try:
        # sort_keys=True ensures {"a":1,"b":2} and {"b":2,"a":1} hash identically
        key_data = json.dumps(
            {"args": [str(a) for a in args], "kwargs": {k: str(v) for k, v in sorted(kwargs.items())}},
            sort_keys=True,
        )
    except (TypeError, ValueError):
        # Fallback: if args can't be serialized, use repr (less stable but won't crash)
        key_data = repr((args, kwargs))

    hash_suffix = hashlib.sha256(key_data.encode()).hexdigest()[:16]
    key_prefix = prefix or func_name
    return f"{key_prefix}:{hash_suffix}"


def cached(ttl: int = 300, key_prefix: str = "") -> Callable[..., Any]:
    """
    Cache async function results in Redis.

    Args:
        ttl:        Time-to-live in seconds. Default 300 (5 min).
        key_prefix: Redis key prefix. Falls back to function name if empty.

    Usage:
        @cached(ttl=600, key_prefix="users")
        async def get_user(user_id: int) -> dict:
            return await db.fetch_user(user_id)
    """
=======
from src.shared.cache.redis_client import get_redis


def cached(ttl_seconds: int = 300, prefix: str = "") -> Callable[..., Any]:
    """Cache function result in Redis with TTL."""
>>>>>>> 3c40219 (chore: initial commit)

    def decorator(func: Callable[..., Any]) -> Callable[..., Any]:
        @functools.wraps(func)
        async def wrapper(*args: Any, **kwargs: Any) -> Any:
<<<<<<< HEAD
            cache_key = _build_cache_key(key_prefix, func.__name__, args, kwargs)
            redis = await get_redis_client()

            try:
                raw = await redis.get(cache_key)
                if raw is not None:
                    payload = json.loads(raw)
                    # Validate it's our sentinel structure, not corrupted/foreign data
                    if isinstance(payload, dict) and _CACHE_HIT_KEY in payload:
                        logger.debug("Cache HIT  key=%s", cache_key)
                        return payload["value"]

                # Cache miss — call the actual function
                logger.debug("Cache MISS key=%s", cache_key)
                result = await func(*args, **kwargs)

                # Wrap in sentinel so None results are cached correctly
                serialized = json.dumps(
                    {_CACHE_HIT_KEY: True, "value": result},
                    default=str,  # fallback for datetime, UUID, etc.
                )
                await redis.setex(cache_key, ttl, serialized)
                logger.debug("Cache SET  key=%s  ttl=%ds", cache_key, ttl)
                return result

            except Exception as exc:
                # Cache errors must NEVER break the main function call.
                # Log and fall through to the real function.
                logger.warning("Cache error for key=%s: %s — calling function directly", cache_key, exc)
                return await func(*args, **kwargs)

            finally:
                await redis.aclose()

        return wrapper

    return decorator


def cache_invalidate(prefix: str) -> Callable[..., Any]:
    """
    Invalidate all Redis keys matching a given prefix pattern.

    Uses Redis SCAN (not KEYS) to iterate — KEYS blocks the server on large datasets.
    SCAN is O(N) but non-blocking, making it safe for production use.

    Args:
        prefix: Key prefix to match. Deletes all keys like "<prefix>:*"

    Usage:
        @cache_invalidate(prefix="users")
        async def update_user(user_id: int, data: dict) -> dict:
            return await db.update_user(user_id, data)
            # All "users:*" keys are cleared after this function returns.
    """

    def decorator(func: Callable[..., Any]) -> Callable[..., Any]:
        @functools.wraps(func)
        async def wrapper(*args: Any, **kwargs: Any) -> Any:
            result = await func(*args, **kwargs)  # Execute first, invalidate after

            redis = await get_redis_client()
            try:
                pattern = f"{prefix}:*"
                deleted_count = 0

                # SCAN iterates in batches — count=100 is a hint, not a guarantee
                # This is non-blocking unlike KEYS which can freeze Redis on large DBs
                async for key in redis.scan_iter(match=pattern, count=100):
                    await redis.delete(key)
                    deleted_count += 1

                logger.info(
                    "cache_invalidate: deleted %d keys matching pattern='%s'",
                    deleted_count,
                    pattern,
                )
            except Exception as exc:
                logger.warning("cache_invalidate error for prefix='%s': %s", prefix, exc)
            finally:
                await redis.aclose()

=======
            key_data = json.dumps({"args": str(args), "kwargs": str(kwargs)}, sort_keys=True)
            cache_key = f"{prefix or func.__name__}:{hashlib.sha256(key_data.encode()).hexdigest()[:16]}"

            redis = await get_redis()
            cached_value = await redis.get(cache_key)
            if cached_value:
                return json.loads(cached_value)

            result = await func(*args, **kwargs)
            await redis.setex(cache_key, ttl_seconds, json.dumps(result, default=str))
>>>>>>> 3c40219 (chore: initial commit)
            return result

        return wrapper

    return decorator
