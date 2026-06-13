from typing import Annotated, Optional

from bson import ObjectId
from fastapi import Depends, Header, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jose import JWTError

from app.core.exceptions import InvalidTokenError, InsufficientPermissionsError
from app.core.security import decode_token
from app.models.user import User, UserRole

security = HTTPBearer(auto_error=False)


async def get_current_user(
    credentials: Annotated[Optional[HTTPAuthorizationCredentials], Depends(security)],
) -> User:
    if not credentials:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={"error_code": "MISSING_TOKEN", "message": "Authentication required"},
            headers={"WWW-Authenticate": "Bearer"},
        )

    try:
        payload = decode_token(credentials.credentials)
        if payload.get("type") != "access":
            raise InvalidTokenError()
        user_id = payload.get("sub")
        if not user_id:
            raise InvalidTokenError()
    except (JWTError, InvalidTokenError):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={"error_code": "INVALID_TOKEN", "message": "Invalid or expired token"},
            headers={"WWW-Authenticate": "Bearer"},
        )

    user = await User.get(ObjectId(user_id))
    if not user or not user.is_active or user.is_deleted:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={"error_code": "USER_NOT_FOUND", "message": "User not found or inactive"},
        )

    return user


CurrentUser = Annotated[User, Depends(get_current_user)]


def require_roles(*roles: UserRole):
    async def _check_roles(current_user: CurrentUser) -> User:
        if current_user.role not in roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail={
                    "error_code": "INSUFFICIENT_PERMISSIONS",
                    "message": f"This action requires one of: {[r.value for r in roles]}",
                },
            )
        return current_user

    return _check_roles


def require_min_role(min_role: UserRole):
    role_hierarchy = [
        UserRole.EXTERNAL,
        UserRole.STUDENT,
        UserRole.ALUMNI,
        UserRole.FACULTY,
        UserRole.HOD,
        UserRole.IQAC,
        UserRole.INSTITUTION_ADMIN,
        UserRole.SUPER_ADMIN,
    ]

    async def _check_min_role(current_user: CurrentUser) -> User:
        try:
            user_level = role_hierarchy.index(current_user.role)
            required_level = role_hierarchy.index(min_role)
        except ValueError:
            raise HTTPException(status_code=403, detail="Invalid role configuration")

        if user_level < required_level:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail={
                    "error_code": "INSUFFICIENT_PERMISSIONS",
                    "message": f"Minimum role required: {min_role.value}",
                },
            )
        return current_user

    return _check_min_role


# Common role dependency shortcuts
AdminUser = Annotated[User, Depends(require_roles(UserRole.SUPER_ADMIN, UserRole.INSTITUTION_ADMIN))]
IQACUser = Annotated[User, Depends(require_roles(UserRole.SUPER_ADMIN, UserRole.INSTITUTION_ADMIN, UserRole.IQAC))]
HODUser = Annotated[User, Depends(require_roles(UserRole.SUPER_ADMIN, UserRole.INSTITUTION_ADMIN, UserRole.IQAC, UserRole.HOD))]
FacultyUser = Annotated[User, Depends(require_roles(UserRole.SUPER_ADMIN, UserRole.INSTITUTION_ADMIN, UserRole.IQAC, UserRole.HOD, UserRole.FACULTY))]
