"""Tests for src/shared/cache — redis_client and decorators."""

import json
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

# ──────────────────────────────────────────────
# redis_client tests
# ──────────────────────────────────────────────

class TestGetPool:
    def test_pool_is_singleton(self):
        """_get_pool() must return the same object on repeated calls."""
        from src.shared.cache.redis_client import _get_pool

        pool1 = _get_pool()
        pool2 = _get_pool()
        assert pool1 is pool2, "Connection pool must be a singleton"


class TestVerifyConnection:
    @pytest.mark.asyncio
    async def test_returns_true_on_successful_ping(self):
        mock_redis = AsyncMock()
        mock_redis.ping.return_value = True

        with patch("src.shared.cache.redis_client.get_redis_client", return_value=mock_redis):
            from src.shared.cache.redis_client import verify_connection
            result = await verify_connection()

        assert result is True
        mock_redis.aclose.assert_called_once()  # must close even on success

    @pytest.mark.asyncio
    async def test_returns_false_on_exception(self):
        mock_redis = AsyncMock()
        mock_redis.ping.side_effect = ConnectionError("Redis down")

        with patch("src.shared.cache.redis_client.get_redis_client", return_value=mock_redis):
            from src.shared.cache.redis_client import verify_connection
            result = await verify_connection()

        assert result is False
        mock_redis.aclose.assert_called_once()  # must close even on failure


class TestGetRedisDependency:
    @pytest.mark.asyncio
    async def test_yields_client_and_closes(self):
        """FastAPI dependency must yield a client and aclose() it after."""
        mock_client = AsyncMock()

        with patch("src.shared.cache.redis_client.Redis", return_value=mock_client):
            from src.shared.cache.redis_client import get_redis
            gen = get_redis()
            client = await gen.__anext__()
            assert client is mock_client

            # Simulate FastAPI tearing down the dependency
            with pytest.raises(StopAsyncIteration):
                await gen.__anext__()

        mock_client.aclose.assert_called_once()


# ──────────────────────────────────────────────
# decorators tests
# ──────────────────────────────────────────────

class TestBuildCacheKey:
    def test_same_args_produce_same_key(self):
        from src.shared.cache.decorators import _build_cache_key
        k1 = _build_cache_key("users", "get_user", (42,), {})
        k2 = _build_cache_key("users", "get_user", (42,), {})
        assert k1 == k2

    def test_different_args_produce_different_key(self):
        from src.shared.cache.decorators import _build_cache_key
        k1 = _build_cache_key("users", "get_user", (1,), {})
        k2 = _build_cache_key("users", "get_user", (2,), {})
        assert k1 != k2

    def test_prefix_used_when_provided(self):
        from src.shared.cache.decorators import _build_cache_key
        key = _build_cache_key("myprefix", "func_name", (), {})
        assert key.startswith("myprefix:")

    def test_func_name_used_when_prefix_empty(self):
        from src.shared.cache.decorators import _build_cache_key
        key = _build_cache_key("", "get_user", (), {})
        assert key.startswith("get_user:")

    def test_kwargs_order_does_not_affect_key(self):
        """kwargs in different insertion order must produce same cache key."""
        from src.shared.cache.decorators import _build_cache_key
        k1 = _build_cache_key("", "f", (), {"a": 1, "b": 2})
        k2 = _build_cache_key("", "f", (), {"b": 2, "a": 1})
        assert k1 == k2


class TestCachedDecorator:
    def _make_redis(self, cached_value=None):
        redis = AsyncMock()
        redis.get.return_value = cached_value
        redis.setex.return_value = True
        return redis

    @pytest.mark.asyncio
    async def test_cache_miss_calls_function_and_stores_result(self):
        redis = self._make_redis(cached_value=None)

        with patch("src.shared.cache.decorators.get_redis_client", return_value=redis):
            from src.shared.cache.decorators import cached

            call_count = 0

            @cached(ttl=60, key_prefix="test")
            async def fetch(x: int):
                nonlocal call_count
                call_count += 1
                return {"id": x}

            result = await fetch(1)

        assert result == {"id": 1}
        assert call_count == 1
        redis.setex.assert_called_once()

    @pytest.mark.asyncio
    async def test_cache_hit_skips_function(self):
        sentinel_payload = json.dumps({"__cached__": True, "value": {"id": 99}})
        redis = self._make_redis(cached_value=sentinel_payload)

        with patch("src.shared.cache.decorators.get_redis_client", return_value=redis):
            from src.shared.cache.decorators import cached

            call_count = 0

            @cached(ttl=60, key_prefix="test")
            async def fetch(x: int):
                nonlocal call_count
                call_count += 1
                return {"id": x}

            result = await fetch(99)

        assert result == {"id": 99}
        assert call_count == 0  # function NOT called
        redis.setex.assert_not_called()

    @pytest.mark.asyncio
    async def test_none_result_is_cached_correctly(self):
        """None return values must be stored and retrieved without being treated as a miss."""
        redis = self._make_redis(cached_value=None)

        with patch("src.shared.cache.decorators.get_redis_client", return_value=redis):
            from src.shared.cache.decorators import cached

            @cached(ttl=60, key_prefix="test")
            async def fetch_none():
                return None

            result = await fetch_none()

        assert result is None
        # Verify it was stored with sentinel
        stored = json.loads(redis.setex.call_args[0][2])
        assert stored["__cached__"] is True
        assert stored["value"] is None

    @pytest.mark.asyncio
    async def test_redis_error_falls_through_to_function(self):
        """If Redis is down, @cached must NOT raise — it calls the real function."""
        redis = AsyncMock()
        redis.get.side_effect = ConnectionError("Redis unavailable")

        with patch("src.shared.cache.decorators.get_redis_client", return_value=redis):
            from src.shared.cache.decorators import cached

            @cached(ttl=60)
            async def fetch():
                return "fallback"

            result = await fetch()

        assert result == "fallback"

    @pytest.mark.asyncio
    async def test_aclose_called_after_success(self):
        redis = self._make_redis(cached_value=None)

        with patch("src.shared.cache.decorators.get_redis_client", return_value=redis):
            from src.shared.cache.decorators import cached

            @cached(ttl=60)
            async def fetch():
                return "ok"

            await fetch()

        redis.aclose.assert_called_once()


class TestCacheInvalidateDecorator:
    @pytest.mark.asyncio
    async def test_invalidate_deletes_matching_keys(self):
        redis = AsyncMock()
        # scan_iter returns an async generator of matching keys
        async def mock_scan_iter(match, count):
            for k in ["users:abc123", "users:def456"]:
                yield k

        redis.scan_iter = mock_scan_iter
        redis.delete = AsyncMock()

        with patch("src.shared.cache.decorators.get_redis_client", return_value=redis):
            from src.shared.cache.decorators import cache_invalidate

            @cache_invalidate(prefix="users")
            async def update():
                return {"updated": True}

            result = await update()

        assert result == {"updated": True}
        assert redis.delete.call_count == 2

    @pytest.mark.asyncio
    async def test_function_executes_before_invalidation(self):
        """Invalidation must happen AFTER the function returns."""
        order = []
        redis = AsyncMock()

        async def mock_scan_iter(match, count):
            order.append("invalidate")
            return
            yield  # make it an async generator

        redis.scan_iter = mock_scan_iter

        with patch("src.shared.cache.decorators.get_redis_client", return_value=redis):
            from src.shared.cache.decorators import cache_invalidate

            @cache_invalidate(prefix="users")
            async def update():
                order.append("function")
                return "done"

            await update()

        assert order == ["function", "invalidate"]

    @pytest.mark.asyncio
    async def test_redis_error_does_not_break_function_result(self):
        redis = AsyncMock()
        redis.scan_iter.side_effect = ConnectionError("Redis down")

        with patch("src.shared.cache.decorators.get_redis_client", return_value=redis):
            from src.shared.cache.decorators import cache_invalidate

            @cache_invalidate(prefix="users")
            async def update():
                return "still works"

            result = await update()

        assert result == "still works"