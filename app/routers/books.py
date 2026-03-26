from typing import Annotated

import pg8000
from fastapi import APIRouter, Depends, Query

from app.deps import get_db
from app.schemas.books import BookCreate, BookRead
from app.security import require_api_key
from app.services import books_service

router = APIRouter(prefix="/books", tags=["books"])


@router.get(
    "",
    response_model=list[BookRead],
    responses={200: {"description": "Lista de libros"}},
)
def get_books(
    conn: Annotated[pg8000.Connection, Depends(get_db)],
    q: Annotated[str | None, Query(description="Búsqueda por título o autor")] = None,
) -> list[BookRead]:
    rows = books_service.list_books(conn, q)
    return [BookRead.model_validate(r) for r in rows]


@router.post(
    "",
    response_model=BookRead,
    status_code=201,
    dependencies=[Depends(require_api_key)],
    responses={
        201: {"description": "Libro creado"},
        409: {"description": "Código duplicado"},
        401: {"description": "API key inválida o ausente"},
    },
)
def post_book(
    conn: Annotated[pg8000.Connection, Depends(get_db)],
    body: BookCreate,
) -> BookRead:
    row = books_service.create_book(conn, body)
    return BookRead.model_validate(row)
