import ssl
from collections.abc import Generator
from urllib.parse import parse_qs, urlparse, unquote

import pg8000

from app.config import get_settings


def _connect() -> pg8000.Connection:
    s = get_settings()
    if s.database_url:
        u = urlparse(s.database_url)
        qs = parse_qs(u.query)
        host = u.hostname or "localhost"
        port = u.port or 5432
        user = unquote(u.username or "")
        password = unquote(u.password or "") if u.password else ""
        database = (u.path or "/").lstrip("/") or "postgres"
        sslmode = (qs.get("sslmode") or [""])[0]
        ssl_ctx = None
        if sslmode in ("require", "verify-ca", "verify-full"):
            ssl_ctx = ssl.create_default_context()
        return pg8000.connect(
            host=host,
            port=port,
            user=user,
            password=password,
            database=database,
            ssl_context=ssl_ctx,
        )
    return pg8000.connect(
        host=s.pghost,
        port=s.pgport,
        user=s.pguser,
        password=s.pgpassword or None,
        database=s.pgdatabase,
    )


def get_db() -> Generator[pg8000.Connection, None, None]:
    """Una conexión nueva por request (MVP; sin pool)."""
    conn = _connect()
    try:
        yield conn
    finally:
        conn.close()
