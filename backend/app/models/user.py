from datetime import datetime
from enum import Enum
from typing import Optional

from beanie import Document, Indexed
from pydantic import EmailStr, Field
from pymongo import IndexModel, ASCENDING


class UserRole(str, Enum):
    SUPER_ADMIN = "super_admin"
    INSTITUTION_ADMIN = "institution_admin"
    IQAC = "iqac"
    HOD = "hod"
    FACULTY = "faculty"
    STUDENT = "student"
    ALUMNI = "alumni"
    EXTERNAL = "external"


class RespondentType(str, Enum):
    ALUMNI = "alumni"
    RECRUITER = "recruiter"
    PARENT = "parent"
    EXTERNAL = "external"


class ExternalMetadata(dict):
    pass


class User(Document):
    email: Indexed(EmailStr, unique=True)
    password_hash: str
    full_name: str
    employee_id: Optional[str] = None
    roll_number: Optional[str] = None

    role: UserRole = UserRole.FACULTY
    permissions: list[str] = Field(default_factory=list)

    institution_id: Optional[str] = None
    department_id: Optional[str] = None
    program_id: Optional[str] = None

    phone: Optional[str] = None
    designation: Optional[str] = None
    profile_image_url: Optional[str] = None

    respondent_type: Optional[RespondentType] = None
    external_metadata: dict = Field(default_factory=dict)

    is_active: bool = True
    is_deleted: bool = False
    email_verified: bool = False
    last_login: Optional[datetime] = None
    login_count: int = 0
    failed_login_attempts: int = 0

    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    created_by: Optional[str] = None

    class Settings:
        name = "users"
        indexes = [
            IndexModel([("department_id", ASCENDING), ("role", ASCENDING)]),
            IndexModel([("institution_id", ASCENDING), ("role", ASCENDING)]),
            IndexModel([("roll_number", ASCENDING)], sparse=True),
        ]
