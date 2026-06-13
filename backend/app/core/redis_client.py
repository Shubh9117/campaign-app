import json
import logging
from typing import Any, Optional

import redis.asyncio as aioredis

from app.core.config import settings

logger = logging.getLogger(__name__)

_redis: Optional[aioredis.Redis] = None
_redis_available: bool = True   # optimistic; set False on first failure


def get_redis() -> aioredis.Redis:
    global _redis
    if _redis is None:
        _redis = aioredis.from_url(
            settings.REDIS_URL,
            encoding="utf-8",
            decode_responses=True,
            socket_connect_timeout=2,
            socket_timeout=2,
        )
    return _redis


async def _exec(coro):
    """Execute a Redis coroutine; return None on any connection error."""
    global _redis_available
    try:
        result = await coro
        _redis_available = True
        return result
    except Exception as exc:
        if _redis_available:
            logger.warning(
                "Redis unavailable — running in degraded mode (no caching, no rate limiting): %s",
                exc,
            )
            _redis_available = False
        return None


async def close_redis() -> None:
    global _redis
    if _redis:
        await _redis.aclose()
        _redis = None


async def cache_set(key: str, value: Any, ttl: int = settings.REDIS_CACHE_TTL) -> None:
    await _exec(get_redis().setex(key, ttl, json.dumps(value)))


async def cache_get(key: str) -> Optional[Any]:
    data = await _exec(get_redis().get(key))
    if data:
        try:
            return json.loads(data)
        except Exception:
            return None
    return None


async def cache_delete(key: str) -> None:
    await _exec(get_redis().delete(key))


async def cache_delete_pattern(pattern: str) -> None:
    keys = await _exec(get_redis().keys(pattern))
    if keys:
        await _exec(get_redis().delete(*keys))


# Refresh token store — degrades gracefully (tokens won't be server-side invalidated)
async def store_refresh_token(user_id: str, token: str) -> None:
    key = f"refresh_token:{user_id}"
    ttl = settings.JWT_REFRESH_TOKEN_EXPIRE_DAYS * 86400
    await _exec(get_redis().setex(key, ttl, token))


async def get_refresh_token(user_id: str) -> Optional[str]:
    return await _exec(get_redis().get(f"refresh_token:{user_id}"))


async def delete_refresh_token(user_id: str) -> None:
    await _exec(get_redis().delete(f"refresh_token:{user_id}"))


# Login attempt tracking — skipped when Redis unavailable
async def increment_login_attempts(email: str) -> int:
    r = get_redis()
    key = f"login_attempts:{email}"
    count = await _exec(r.incr(key))
    if count == 1:
        await _exec(r.expire(key, 900))
    return count or 0


async def reset_login_attempts(email: str) -> None:
    await _exec(get_redis().delete(f"login_attempts:{email}"))


async def get_login_attempts(email: str) -> int:
    val = await _exec(get_redis().get(f"login_attempts:{email}"))
    return int(val) if val else 0
