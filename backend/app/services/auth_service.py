from datetime import datetime, timezone

import structlog

from app.core.config import settings
from app.core.exceptions import (
    AccountLockedError,
    InvalidCredentialsError,
    InvalidTokenError,
    NotFoundError,
)
from app.core.redis_client import (
    delete_refresh_token,
    get_login_attempts,
    get_refresh_token,
    increment_login_attempts,
    reset_login_attempts,
    store_refresh_token,
)
from app.core.security import (
    create_access_token,
    create_refresh_token,
    decode_token,
    hash_password,
    verify_password,
)
from app.models.user import User

logger = structlog.get_logger()

MAX_LOGIN_ATTEMPTS = 5


async def authenticate_user(email: str, password: str) -> User:
    attempts = await get_login_attempts(email)
    if attempts >= MAX_LOGIN_ATTEMPTS:
        raise AccountLockedError()

    user = await User.find_one(User.email == email, User.is_deleted == False)
    if not user or not verify_password(password, user.password_hash):
        await increment_login_attempts(email)
        raise InvalidCredentialsError()

    if not user.is_active:
        raise InvalidCredentialsError()

    await reset_login_attempts(email)

    user.last_login = datetime.now(timezone.utc)
    user.login_count += 1
    user.failed_login_attempts = 0
    await user.save()

    logger.info("user_login", user_id=str(user.id), email=email, role=user.role)
    return user


async def create_tokens(user: User) -> dict:
    additional_claims = {
        "role": user.role.value,
        "institution_id": user.institution_id,
        "department_id": user.department_id,
    }
    access_token = create_access_token(str(user.id), additional_claims)
    refresh_token = create_refresh_token(str(user.id))

    await store_refresh_token(str(user.id), refresh_token)

    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer",
        "expires_in": settings.JWT_ACCESS_TOKEN_EXPIRE_MINUTES * 60,
    }


async def refresh_access_token(refresh_token_str: str) -> dict:
    from jose import JWTError

    try:
        payload = decode_token(refresh_token_str)
    except JWTError:
        raise InvalidTokenError()

    if payload.get("type") != "refresh":
        raise InvalidTokenError()

    user_id = payload.get("sub")
    if not user_id:
        raise InvalidTokenError()

    stored_token = await get_refresh_token(user_id)
    if not stored_token or stored_token != refresh_token_str:
        raise InvalidTokenError()

    from bson import ObjectId

    user = await User.get(ObjectId(user_id))
    if not user or not user.is_active or user.is_deleted:
        raise InvalidTokenError()

    return await create_tokens(user)


async def logout_user(user_id: str) -> None:
    await delete_refresh_token(user_id)
    logger.info("user_logout", user_id=user_id)


async def change_password(user: User, current_password: str, new_password: str) -> None:
    if not verify_password(current_password, user.password_hash):
        raise InvalidCredentialsError()
    user.password_hash = hash_password(new_password)
    user.updated_at = datetime.utcnow()
    await user.save()
    await delete_refresh_token(str(user.id))
