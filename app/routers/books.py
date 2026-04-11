from typing import Annotated

import pg8000
from fastapi import APIRouter, Depends, Query
from fastapi.responses import Response

from app.books_cache import get_books_list_cached, invalidate_books_list_cache
from app.deps import get_db
from app.redis_util import get_redis_client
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
    response: Response,
    conn: Annotated[pg8000.Connection, Depends(get_db)],
    q: Annotated[str | None, Query(description="Búsqueda por título o autor")] = None,
) -> list[BookRead]:
    r = get_redis_client()
    rows, cache_hit = get_books_list_cached(r, conn, q)
    response.headers["X-Cache"] = "HIT" if cache_hit else "MISS"
    return [BookRead.model_validate(x) for x in rows]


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
    invalidate_books_list_cache(get_redis_client())
    return BookRead.model_validate(row)
