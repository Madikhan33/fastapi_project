"""
Users API endpoints — пример CRUD.

Замените под свой проект.
"""

import uuid

from fastapi import APIRouter, status

from src.api.dependencies import DBSession, PaginationDep
from src.common.schemas import PaginatedResponse, IDResponse, StatusResponse
from src.common.pagination import paginate
from src.core.exceptions import NotFoundException, AlreadyExistsException
from src.infrastructure.database.models import UserModel
from src.infrastructure.database.repositories import UserRepository
from pydantic import BaseModel, Field
from src.common.schemas import BaseSchema, TimestampSchema


# ── Schemas ──────────────────────────────────────────────


class UserCreateRequest(BaseSchema):
    email: str = Field(max_length=255)
    username: str = Field(max_length=150)
    password: str = Field(min_length=6, max_length=128)


class UserUpdateRequest(BaseSchema):
    username: str | None = Field(default=None, max_length=150)
    bio: str | None = None


class UserResponse(TimestampSchema):
    id: uuid.UUID
    email: str
    username: str
    is_active: bool
    bio: str | None = None


# ── Router ───────────────────────────────────────────────

router = APIRouter(prefix="/users", tags=["Users"])


@router.get(
    "",
    response_model=PaginatedResponse[UserResponse],
    summary="Список пользователей",
)
async def list_users(
    db: DBSession,
    pagination: PaginationDep,
) -> PaginatedResponse:
    from sqlalchemy import select

    query = select(UserModel)
    return await paginate(db, query, pagination, response_schema=UserResponse)


@router.get(
    "/{user_id}",
    response_model=UserResponse,
    summary="Получить пользователя по ID",
)
async def get_user(user_id: uuid.UUID, db: DBSession) -> UserResponse:
    repo = UserRepository(db)
    user = await repo.get_by_id(user_id)
    if user is None:
        raise NotFoundException("User", user_id)
    return UserResponse.model_validate(user)


@router.post(
    "",
    response_model=IDResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Создать пользователя",
)
async def create_user(body: UserCreateRequest, db: DBSession) -> IDResponse:
    repo = UserRepository(db)

    # Проверить уникальность
    if await repo.get_by_email(body.email):
        raise AlreadyExistsException(message=f"Email {body.email} уже занят")
    if await repo.get_by_username(body.username):
        raise AlreadyExistsException(message=f"Username {body.username} уже занят")

    user = await repo.create(
        email=body.email,
        username=body.username,
        hashed_password=body.password,  # TODO: hash password
    )
    await db.commit()
    return IDResponse(id=user.id)


@router.patch(
    "/{user_id}",
    response_model=UserResponse,
    summary="Обновить пользователя",
)
async def update_user(
    user_id: uuid.UUID,
    body: UserUpdateRequest,
    db: DBSession,
) -> UserResponse:
    repo = UserRepository(db)
    update_data = body.model_dump(exclude_unset=True)
    if not update_data:
        raise NotFoundException("User", user_id)

    user = await repo.update(user_id, **update_data)
    if user is None:
        raise NotFoundException("User", user_id)

    await db.commit()
    return UserResponse.model_validate(user)


@router.delete(
    "/{user_id}",
    response_model=StatusResponse,
    summary="Удалить пользователя",
)
async def delete_user(user_id: uuid.UUID, db: DBSession) -> StatusResponse:
    repo = UserRepository(db)
    deleted = await repo.delete(user_id)
    if not deleted:
        raise NotFoundException("User", user_id)
    await db.commit()
    return StatusResponse(message=f"User {user_id} удалён")
