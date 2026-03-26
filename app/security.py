from typing import Annotated

from fastapi import Header

from app.config import get_settings
from app.exceptions import BiblioHTTPException


def require_api_key(
    authorization: Annotated[str | None, Header()] = None,
) -> None:
    key = (get_settings().bibliotech_api_key or "").strip()
    if not key:
        return
    if not authorization or not authorization.lower().startswith("bearer "):
        raise BiblioHTTPException(401, "No autorizado")
    token = authorization[7:].strip()
    if token != key:
        raise BiblioHTTPException(401, "No autorizado")
