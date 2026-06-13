from datetime import datetime
from typing import Optional

import structlog
from bson import ObjectId

from app.core.exceptions import AlreadyExistsError, NotFoundError
from app.core.security import hash_password
from app.models.user import User, UserRole
from app.schemas.user import UserCreate

logger = structlog.get_logger()


async def get_user_by_id(user_id: str) -> User:
    user = await User.get(ObjectId(user_id))
    if not user or user.is_deleted:
        raise NotFoundError("User")
    return user


async def get_user_by_email(email: str) -> Optional[User]:
    return await User.find_one({"email": email, "is_deleted": False})


async def create_user(body: UserCreate, created_by: Optional[str] = None) -> User:
    existing = await User.find_one({"email": body.email})
    if existing:
        raise AlreadyExistsError("User with this email")

    user = User(
        email=body.email,
        password_hash=hash_password(body.password),
        full_name=body.full_name,
        role=body.role,
        institution_id=body.institution_id,
        department_id=body.department_id,
        program_id=body.program_id,
        employee_id=body.employee_id,
        roll_number=body.roll_number,
        phone=body.phone,
        designation=body.designation,
        created_by=created_by,
    )
    await user.insert()
    logger.info("user_created", user_id=str(user.id), email=user.email, role=user.role)
    return user


async def get_users_by_role(
    institution_id: str,
    role: UserRole,
    department_id: Optional[str] = None,
    program_id: Optional[str] = None,
) -> list[User]:
    query: dict = {
        "institution_id": institution_id,
        "role": role,
        "is_active": True,
        "is_deleted": False,
    }
    if department_id:
        query["department_id"] = department_id
    if program_id:
        query["program_id"] = program_id
    return await User.find(query).to_list()


async def bulk_create_users(
    users_data: list[dict],
    institution_id: str,
    created_by: str,
) -> tuple[int, int, list[str]]:
    """Returns (created_count, skipped_count, errors)."""
    created = 0
    skipped = 0
    errors = []

    for data in users_data:
        try:
            email = data.get("email", "").strip().lower()
            if not email:
                errors.append(f"Missing email in row")
                continue

            existing = await User.find_one({"email": email})
            if existing:
                skipped += 1
                continue

            user = User(
                email=email,
                password_hash=hash_password(data.get("password", email)),
                full_name=data.get("full_name", email),
                role=data.get("role", UserRole.STUDENT),
                institution_id=institution_id,
                department_id=data.get("department_id"),
                program_id=data.get("program_id"),
                roll_number=data.get("roll_number"),
                employee_id=data.get("employee_id"),
                created_by=created_by,
            )
            await user.insert()
            created += 1
        except Exception as e:
            errors.append(f"Error for {data.get('email', 'unknown')}: {str(e)}")

    logger.info("bulk_users_created", created=created, skipped=skipped, errors=len(errors))
    return created, skipped, errors
