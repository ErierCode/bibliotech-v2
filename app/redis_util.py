"""Cliente Redis compartido (sync) para caché cache-aside."""

from __future__ import annotations

import redis

from app.config import get_settings

_client: redis.Redis | None = None


def get_redis_client() -> redis.Redis | None:
    """Devuelve un cliente Redis o None si REDIS_URL no está configurada."""
    global _client
    s = get_settings()
    if not (s.redis_url and s.redis_url.strip()):
        return None
    if _client is None:
        _client = redis.Redis.from_url(
            s.redis_url.strip(),
            decode_responses=True,
            socket_connect_timeout=3,
            socket_timeout=3,
        )
    return _client


def close_redis_client() -> None:
    """Cierra el pool (apagado de app o tests)."""
    global _client
    if _client is not None:
        _client.close()
    _client = None
