from datetime import datetime
from typing import Optional

from pydantic import BaseModel, EmailStr

from app.models.user import UserRole, RespondentType


class UserCreate(BaseModel):
    email: EmailStr
    password: str
    full_name: str
    role: UserRole = UserRole.FACULTY
    institution_id: str
    department_id: Optional[str] = None
    program_id: Optional[str] = None
    employee_id: Optional[str] = None
    roll_number: Optional[str] = None
    phone: Optional[str] = None
    designation: Optional[str] = None


class UserUpdate(BaseModel):
    full_name: Optional[str] = None
    phone: Optional[str] = None
    designation: Optional[str] = None
    profile_image_url: Optional[str] = None
    department_id: Optional[str] = None


class UserResponse(BaseModel):
    id: str
    email: str
    full_name: str
    role: UserRole
    institution_id: Optional[str]
    department_id: Optional[str]
    program_id: Optional[str]
    employee_id: Optional[str]
    roll_number: Optional[str]
    phone: Optional[str]
    designation: Optional[str]
    profile_image_url: Optional[str]
    is_active: bool
    email_verified: bool
    last_login: Optional[datetime]
    created_at: datetime


class UserListResponse(BaseModel):
    items: list[UserResponse]
    total: int
    page: int
    per_page: int
