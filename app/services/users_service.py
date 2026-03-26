from typing import Any

import pg8000
import pg8000.dbapi as dbapi

from app.db_util import fetchall_dicts, fetchone_dict
from app.exceptions import BiblioHTTPException
from app.schemas.users import UserCreate, UserUpdate


def list_users(conn: pg8000.Connection) -> list[dict[str, Any]]:
    cur = conn.cursor()
    try:
        cur.execute("SELECT id, name, identifier, contact FROM users ORDER BY id")
        return fetchall_dicts(cur)
    finally:
        cur.close()


def create_user(conn: pg8000.Connection, data: UserCreate) -> dict[str, Any]:
    cur = conn.cursor()
    try:
        cur.execute(
            """
            INSERT INTO users (name, identifier, contact)
            VALUES (%s, %s, %s)
            RETURNING id, name, identifier, contact
            """,
            (data.name, data.identifier, data.contact),
        )
        row = fetchone_dict(cur)
        conn.commit()
        return row or {}
    except dbapi.IntegrityError as e:
        conn.rollback()
        raise BiblioHTTPException(
            409, "Ya existe un usuario con ese identificador"
        ) from e
    except Exception:
        conn.rollback()
        raise
    finally:
        cur.close()


def update_user(
    conn: pg8000.Connection, user_id: int, data: UserUpdate
) -> dict[str, Any]:
    if not data.model_fields_set:
        raise BiblioHTTPException(
            400, "Envíe al menos un campo: name, identifier o contact"
        )
    cur = conn.cursor()
    try:
        cur.execute(
            "SELECT id, name, identifier, contact FROM users WHERE id = %s",
            (user_id,),
        )
        row = fetchone_dict(cur)
        if not row:
            raise BiblioHTTPException(404, "Usuario no encontrado")

        name = data.name if "name" in data.model_fields_set else row["name"]
        identifier = (
            data.identifier if "identifier" in data.model_fields_set else row["identifier"]
        )
        contact = data.contact if "contact" in data.model_fields_set else row["contact"]

        if "name" in data.model_fields_set and (data.name is None or data.name == ""):
            raise BiblioHTTPException(400, "El nombre no puede estar vacío")
        if "identifier" in data.model_fields_set and (
            data.identifier is None or data.identifier == ""
        ):
            raise BiblioHTTPException(400, "El identificador no puede estar vacío")

        cur.execute(
            """
            UPDATE users SET name = %s, identifier = %s, contact = %s
            WHERE id = %s
            RETURNING id, name, identifier, contact
            """,
            (name, identifier, contact, user_id),
        )
        out = fetchone_dict(cur)
        conn.commit()
        return out or {}
    except BiblioHTTPException:
        conn.rollback()
        raise
    except dbapi.IntegrityError as e:
        conn.rollback()
        raise BiblioHTTPException(
            409, "Ya existe un usuario con ese identificador"
        ) from e
    except Exception:
        conn.rollback()
        raise
    finally:
        cur.close()
