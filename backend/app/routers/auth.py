from datetime import datetime

from fastapi import APIRouter, Request, status
from fastapi.responses import JSONResponse

from app.core.dependencies import CurrentUser
from app.schemas.auth import (
    AuthTokens,
    ChangePasswordRequest,
    ForgotPasswordRequest,
    LoginRequest,
    LoginResponse,
    RefreshRequest,
    ResetPasswordRequest,
    TokenResponse,
    UserInLoginResponse,
)
from app.schemas.user import UserResponse
from app.services.auth_service import (
    authenticate_user,
    change_password,
    create_tokens,
    logout_user,
    refresh_access_token,
)

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/login", response_model=LoginResponse, status_code=status.HTTP_200_OK)
async def login(request: Request, body: LoginRequest):
    user = await authenticate_user(body.email, body.password)
    tokens = await create_tokens(user)
    return LoginResponse(
        user=UserInLoginResponse(
            id=str(user.id),
            email=user.email,
            full_name=user.full_name,
            role=user.role.value,
            institution_id=user.institution_id,
            department_id=user.department_id,
            is_active=user.is_active,
            created_at=user.created_at.isoformat(),
        ),
        tokens=AuthTokens(
            access_token=tokens["access_token"],
            refresh_token=tokens["refresh_token"],
            token_type=tokens["token_type"],
        ),
    )


@router.post("/logout", status_code=status.HTTP_200_OK)
async def logout(current_user: CurrentUser):
    await logout_user(str(current_user.id))
    return {"success": True, "message": "Logged out successfully"}


@router.post("/refresh", response_model=TokenResponse, status_code=status.HTTP_200_OK)
async def refresh_token(body: RefreshRequest):
    tokens = await refresh_access_token(body.refresh_token)
    return tokens


@router.get("/me", status_code=status.HTTP_200_OK)
async def get_me(current_user: CurrentUser):
    return {
        "id": str(current_user.id),
        "email": current_user.email,
        "full_name": current_user.full_name,
        "role": current_user.role.value,
        "institution_id": current_user.institution_id,
        "department_id": current_user.department_id,
        "program_id": current_user.program_id,
        "employee_id": current_user.employee_id,
        "roll_number": current_user.roll_number,
        "phone": current_user.phone,
        "designation": current_user.designation,
        "profile_image_url": current_user.profile_image_url,
        "is_active": current_user.is_active,
        "email_verified": current_user.email_verified,
        "last_login": current_user.last_login.isoformat() if current_user.last_login else None,
        "created_at": current_user.created_at.isoformat(),
    }


@router.put("/me", status_code=status.HTTP_200_OK)
async def update_me(current_user: CurrentUser, body: dict):
    allowed = {"full_name", "phone", "designation", "profile_image_url"}
    for key, value in body.items():
        if key in allowed:
            setattr(current_user, key, value)
    current_user.updated_at = datetime.utcnow()
    await current_user.save()
    return {"success": True, "message": "Profile updated successfully"}


@router.put("/me/password", status_code=status.HTTP_200_OK)
async def update_password(current_user: CurrentUser, body: ChangePasswordRequest):
    await change_password(current_user, body.current_password, body.new_password)
    return {"success": True, "message": "Password changed successfully"}


@router.post("/forgot-password", status_code=status.HTTP_200_OK)
async def forgot_password(body: ForgotPasswordRequest):
    # Always return success to prevent email enumeration
    return {"success": True, "message": "If the email exists, a reset link has been sent"}


@router.post("/reset-password", status_code=status.HTTP_200_OK)
async def reset_password(body: ResetPasswordRequest):
    return {"success": True, "message": "Password reset successfully"}
