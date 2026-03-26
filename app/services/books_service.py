from typing import Any

import pg8000
import pg8000.dbapi as dbapi

from app.db_util import fetchall_dicts, fetchone_dict
from app.exceptions import BiblioHTTPException
from app.schemas.books import BookCreate


def list_books(conn: pg8000.Connection, q: str | None) -> list[dict[str, Any]]:
    cur = conn.cursor()
    try:
        if q and q.strip():
            term = f"%{q.strip()}%"
            cur.execute(
                """
                SELECT id, title, author, code, status
                FROM books
                WHERE title ILIKE %s OR author ILIKE %s
                ORDER BY id
                """,
                (term, term),
            )
        else:
            cur.execute(
                "SELECT id, title, author, code, status FROM books ORDER BY id"
            )
        return fetchall_dicts(cur)
    finally:
        cur.close()


def create_book(conn: pg8000.Connection, data: BookCreate) -> dict[str, Any]:
    cur = conn.cursor()
    try:
        cur.execute(
            """
            INSERT INTO books (title, author, code, status)
            VALUES (%s, %s, %s, 'Disponible')
            RETURNING id, title, author, code, status
            """,
            (data.title, data.author, data.code),
        )
        row = fetchone_dict(cur)
        conn.commit()
        return row or {}
    except dbapi.IntegrityError as e:
        conn.rollback()
        raise BiblioHTTPException(409, "Ya existe un libro con ese código") from e
    except Exception:
        conn.rollback()
        raise
    finally:
        cur.close()
