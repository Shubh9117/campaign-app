from datetime import datetime
from enum import Enum
from typing import Optional

from beanie import Document
from pydantic import Field
from pymongo import IndexModel, ASCENDING


class SubjectType(str, Enum):
    CORE = "core"
    ELECTIVE = "elective"
    LAB = "lab"
    PROJECT = "project"
    SEMINAR = "seminar"


class Subject(Document):
    program_id: str
    department_id: str
    institution_id: str

    subject_code: str
    name: str
    credits: int = 3

    semester: int
    year: int
    subject_type: SubjectType = SubjectType.CORE

    academic_year: str
    section: Optional[str] = None
    faculty_id: Optional[str] = None

    co_ids: list[str] = Field(default_factory=list)

    is_active: bool = True
    is_deleted: bool = False

    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    class Settings:
        name = "subjects"
        indexes = [
            IndexModel([("program_id", ASCENDING), ("academic_year", ASCENDING), ("semester", ASCENDING)]),
            IndexModel([("faculty_id", ASCENDING), ("academic_year", ASCENDING)]),
            IndexModel([("institution_id", ASCENDING), ("subject_code", ASCENDING), ("academic_year", ASCENDING)]),
        ]
