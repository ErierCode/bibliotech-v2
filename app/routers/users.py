from typing import Annotated

import pg8000
from fastapi import APIRouter, Depends

from app.deps import get_db
from app.schemas.users import UserCreate, UserRead, UserUpdate
from app.security import require_api_key
from app.services import users_service

router = APIRouter(prefix="/users", tags=["users"])


@router.get("", response_model=list[UserRead])
def get_users(conn: Annotated[pg8000.Connection, Depends(get_db)]) -> list[UserRead]:
    rows = users_service.list_users(conn)
    return [UserRead.model_validate(r) for r in rows]


@router.post(
    "",
    response_model=UserRead,
    status_code=201,
    dependencies=[Depends(require_api_key)],
)
def post_user(
    conn: Annotated[pg8000.Connection, Depends(get_db)],
    body: UserCreate,
) -> UserRead:
    row = users_service.create_user(conn, body)
    return UserRead.model_validate(row)


@router.patch(
    "/{user_id}",
    response_model=UserRead,
    dependencies=[Depends(require_api_key)],
)
def patch_user(
    conn: Annotated[pg8000.Connection, Depends(get_db)],
    user_id: int,
    body: UserUpdate,
) -> UserRead:
    row = users_service.update_user(conn, user_id, body)
    return UserRead.model_validate(row)
