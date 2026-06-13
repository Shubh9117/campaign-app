from datetime import datetime
from typing import Optional

from fastapi import APIRouter, Query, status

from app.core.dependencies import AdminUser, CurrentUser, HODUser
from app.core.exceptions import AlreadyExistsError, NotFoundError, http_not_found
from app.core.security import hash_password
from app.models.user import User, UserRole
from app.schemas.user import UserCreate, UserListResponse, UserResponse, UserUpdate

router = APIRouter(prefix="/users", tags=["Users"])


@router.get("", status_code=status.HTTP_200_OK)
async def list_users(
    current_user: HODUser,
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
    role: Optional[UserRole] = None,
    department_id: Optional[str] = None,
    is_active: Optional[bool] = None,
    search: Optional[str] = None,
):
    query_filter = {
        "institution_id": current_user.institution_id,
        "is_deleted": False,
    }

    if role:
        query_filter["role"] = role
    if is_active is not None:
        query_filter["is_active"] = is_active

    # HODs can only see their own department
    if current_user.role == UserRole.HOD and not department_id:
        query_filter["department_id"] = current_user.department_id
    elif department_id:
        query_filter["department_id"] = department_id

    skip = (page - 1) * per_page
    total = await User.find(query_filter).count()
    users = await User.find(query_filter).skip(skip).limit(per_page).to_list()

    return {
        "success": True,
        "data": [_user_to_dict(u) for u in users],
        "meta": {"page": page, "per_page": per_page, "total": total},
    }


@router.post("", status_code=status.HTTP_201_CREATED)
async def create_user(current_user: AdminUser, body: UserCreate):
    existing = await User.find_one(User.email == body.email)
    if existing:
        raise AlreadyExistsError("User with this email")

    user = User(
        email=body.email,
        password_hash=hash_password(body.password),
        full_name=body.full_name,
        role=body.role,
        institution_id=body.institution_id or current_user.institution_id,
        department_id=body.department_id,
        program_id=body.program_id,
        employee_id=body.employee_id,
        roll_number=body.roll_number,
        phone=body.phone,
        designation=body.designation,
        created_by=str(current_user.id),
    )
    await user.insert()

    return {"success": True, "message": "User created", "data": _user_to_dict(user)}


@router.get("/{user_id}", status_code=status.HTTP_200_OK)
async def get_user(user_id: str, current_user: HODUser):
    from bson import ObjectId

    user = await User.get(ObjectId(user_id))
    if not user or user.is_deleted:
        raise http_not_found("User")

    return {"success": True, "data": _user_to_dict(user)}


@router.put("/{user_id}", status_code=status.HTTP_200_OK)
async def update_user(user_id: str, current_user: AdminUser, body: UserUpdate):
    from bson import ObjectId

    user = await User.get(ObjectId(user_id))
    if not user or user.is_deleted:
        raise http_not_found("User")

    for key, value in body.model_dump(exclude_none=True).items():
        setattr(user, key, value)
    user.updated_at = datetime.utcnow()
    await user.save()

    return {"success": True, "message": "User updated", "data": _user_to_dict(user)}


@router.delete("/{user_id}", status_code=status.HTTP_200_OK)
async def delete_user(user_id: str, current_user: AdminUser):
    from bson import ObjectId

    user = await User.get(ObjectId(user_id))
    if not user or user.is_deleted:
        raise http_not_found("User")

    user.is_deleted = True
    user.is_active = False
    user.updated_at = datetime.utcnow()
    await user.save()

    return {"success": True, "message": "User deleted"}


@router.post("/bulk-import", status_code=status.HTTP_200_OK)
async def bulk_import_users(current_user: AdminUser, body: dict):
    from app.services.user_service import bulk_create_users
    users_data = body.get("users", [])
    if not users_data:
        return {"success": False, "message": "No user data provided"}

    created, skipped, errors = await bulk_create_users(
        users_data=users_data,
        institution_id=current_user.institution_id,
        created_by=str(current_user.id),
    )
    return {
        "success": True,
        "message": f"Import complete: {created} created, {skipped} skipped",
        "data": {"created": created, "skipped": skipped, "errors": errors},
    }


def _user_to_dict(user: User) -> dict:
    return {
        "id": str(user.id),
        "email": user.email,
        "full_name": user.full_name,
        "role": user.role.value,
        "institution_id": user.institution_id,
        "department_id": user.department_id,
        "program_id": user.program_id,
        "employee_id": user.employee_id,
        "roll_number": user.roll_number,
        "phone": user.phone,
        "designation": user.designation,
        "is_active": user.is_active,
        "created_at": user.created_at.isoformat(),
    }
