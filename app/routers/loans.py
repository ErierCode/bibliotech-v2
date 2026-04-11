from typing import Annotated

import pg8000
from fastapi import APIRouter, Depends

from app.books_cache import invalidate_books_list_cache
from app.deps import get_db
from app.redis_util import get_redis_client
from app.schemas.loans import ActiveLoanRead, LoanCreate, LoanRead
from app.security import require_api_key
from app.services import loans_service

router = APIRouter(prefix="/loans", tags=["loans"])


@router.get("/active", response_model=list[ActiveLoanRead])
def get_active_loans(
    conn: Annotated[pg8000.Connection, Depends(get_db)],
) -> list[ActiveLoanRead]:
    rows = loans_service.list_active_loans(conn)
    return [ActiveLoanRead.model_validate(r) for r in rows]


@router.post(
    "",
    response_model=LoanRead,
    status_code=201,
    dependencies=[Depends(require_api_key)],
)
def post_loan(
    conn: Annotated[pg8000.Connection, Depends(get_db)],
    body: LoanCreate,
) -> LoanRead:
    row = loans_service.create_loan(conn, body)
    invalidate_books_list_cache(get_redis_client())
    return LoanRead.model_validate(row)


@router.post(
    "/{loan_id}/return",
    response_model=LoanRead,
    dependencies=[Depends(require_api_key)],
)
def post_return(
    conn: Annotated[pg8000.Connection, Depends(get_db)],
    loan_id: int,
) -> LoanRead:
    row = loans_service.return_loan(conn, loan_id)
    invalidate_books_list_cache(get_redis_client())
    return LoanRead.model_validate(row)
