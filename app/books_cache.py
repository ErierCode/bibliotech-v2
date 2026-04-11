"""
Caché cache-aside para listado de libros (GET /books).

Claves Redis:
- biblio:books:list_epoch — contador para invalidar listas tras cambios en catálogo o estado de libro.
- biblio:books:list:e{epoch}:{digest} — JSON del listado para la búsqueda q (digest = MD5 de q normalizado).
"""

from __future__ import annotations

import hashlib
import json
import logging
from typing import Any

import pg8000
import redis

from app.config import get_settings
from app.services import books_service

logger = logging.getLogger(__name__)

EPOCH_KEY = "biblio:books:list_epoch"


def _normalized_q(q: str | None) -> str:
    return (q or "").strip()


def _digest(q_norm: str) -> str:
    return hashlib.md5(q_norm.encode("utf-8")).hexdigest()


def _list_cache_key(epoch: str, q_norm: str) -> str:
    return f"biblio:books:list:e{epoch}:{_digest(q_norm)}"


def _get_epoch(r: redis.Redis) -> str:
    raw = r.get(EPOCH_KEY)
    if raw is None:
        return "0"
    return str(raw)


def invalidate_books_list_cache(r: redis.Redis | None) -> None:
    """Incrementa epoch: invalida entradas de listado sin SCAN."""
    if r is None:
        return
    try:
        r.incr(EPOCH_KEY)
    except redis.RedisError as e:
        logger.warning("Redis invalidate list cache failed: %s", e)


def get_books_list_cached(
    r: redis.Redis | None,
    conn: pg8000.Connection,
    q: str | None,
) -> tuple[list[dict[str, Any]], bool]:
    """
    Devuelve (filas como dicts, cache_hit).

    Si Redis no está disponible o falla, consulta solo PostgreSQL (cache miss lógico).
    """
    q_norm = _normalized_q(q)
    settings = get_settings()
    ttl = settings.cache_ttl_seconds if settings.cache_ttl_seconds > 0 else 120

    if r is None:
        rows = books_service.list_books(conn, q)
        return rows, False

    try:
        epoch = _get_epoch(r)
        key = _list_cache_key(epoch, q_norm)
        cached = r.get(key)
        if cached is not None:
            data = json.loads(cached)
            if isinstance(data, list):
                return data, True
    except (redis.RedisError, json.JSONDecodeError, TypeError) as e:
        logger.warning("Redis read cache failed: %s", e)

    rows = books_service.list_books(conn, q)

    try:
        epoch = _get_epoch(r)
        key = _list_cache_key(epoch, q_norm)
        r.setex(key, ttl, json.dumps(rows, default=str))
    except redis.RedisError as e:
        logger.warning("Redis write cache failed: %s", e)

    return rows, False
