from typing import Any

import pg8000
import pg8000.dbapi as dbapi

from app.config import get_settings
from app.db_util import fetchall_dicts, fetchone_dict
from app.exceptions import BiblioHTTPException
from app.schemas.loans import LoanCreate


def _loan_days() -> int:
    n = get_settings().loan_days_default
    return n if n > 0 else 14


def create_loan(conn: pg8000.Connection, data: LoanCreate) -> dict[str, Any]:
    days = _loan_days()
    cur = conn.cursor()
    try:
        cur.execute(
            "SELECT id, status FROM books WHERE id = %s FOR UPDATE",
            (data.book_id,),
        )
        book = fetchone_dict(cur)
        if not book:
            conn.rollback()
            raise BiblioHTTPException(404, "Libro no encontrado")
        if book["status"] != "Disponible":
            conn.rollback()
            raise BiblioHTTPException(400, "El libro no está disponible")

        cur.execute("SELECT id FROM users WHERE id = %s", (data.user_id,))
        if not fetchone_dict(cur):
            conn.rollback()
            raise BiblioHTTPException(404, "Usuario no encontrado")

        cur.execute(
            """
            INSERT INTO loans (user_id, book_id, loan_date, due_date, status)
            VALUES (%s, %s, NOW(), NOW() + (%s * INTERVAL '1 day'), 'Activo')
            RETURNING id, user_id, book_id, loan_date, due_date, return_date, status
            """,
            (data.user_id, data.book_id, days),
        )
        loan_row = fetchone_dict(cur)

        cur.execute(
            "UPDATE books SET status = 'Prestado' WHERE id = %s",
            (data.book_id,),
        )
        conn.commit()
        return loan_row or {}
    except BiblioHTTPException:
        conn.rollback()
        raise
    except dbapi.IntegrityError as e:
        conn.rollback()
        raise BiblioHTTPException(400, "El libro no está disponible") from e
    except Exception:
        conn.rollback()
        raise
    finally:
        cur.close()


def return_loan(conn: pg8000.Connection, loan_id: int) -> dict[str, Any]:
    cur = conn.cursor()
    try:
        cur.execute(
            "SELECT id, book_id, status FROM loans WHERE id = %s FOR UPDATE",
            (loan_id,),
        )
        loan = fetchone_dict(cur)
        if not loan:
            conn.rollback()
            raise BiblioHTTPException(404, "Préstamo no encontrado")
        if loan["status"] != "Activo":
            conn.rollback()
            raise BiblioHTTPException(400, "El préstamo ya fue devuelto")

        cur.execute(
            """
            UPDATE loans SET status = 'Devuelto', return_date = NOW()
            WHERE id = %s
            """,
            (loan_id,),
        )
        cur.execute(
            "UPDATE books SET status = 'Disponible' WHERE id = %s",
            (loan["book_id"],),
        )
        cur.execute(
            """
            SELECT id, user_id, book_id, loan_date, due_date, return_date, status
            FROM loans WHERE id = %s
            """,
            (loan_id,),
        )
        out = fetchone_dict(cur)
        conn.commit()
        return out or {}
    except BiblioHTTPException:
        conn.rollback()
        raise
    except Exception:
        conn.rollback()
        raise
    finally:
        cur.close()


def list_active_loans(conn: pg8000.Connection) -> list[dict[str, Any]]:
    cur = conn.cursor()
    try:
        cur.execute(
            """
            SELECT l.id, l.user_id, l.book_id, l.loan_date, l.due_date, l.return_date, l.status,
                   u.name AS user_name, u.identifier AS user_identifier,
                   b.title AS book_title, b.code AS book_code
            FROM loans l
            JOIN users u ON u.id = l.user_id
            JOIN books b ON b.id = l.book_id
            WHERE l.status = 'Activo'
            ORDER BY l.loan_date
            """
        )
        return fetchall_dicts(cur)
    finally:
        cur.close()
