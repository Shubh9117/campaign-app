from datetime import datetime
from enum import Enum
from typing import Optional

from beanie import Document
from pydantic import Field
from pymongo import IndexModel, ASCENDING


class BloomLevel(str, Enum):
    REMEMBER = "Remember"
    UNDERSTAND = "Understand"
    APPLY = "Apply"
    ANALYZE = "Analyze"
    EVALUATE = "Evaluate"
    CREATE = "Create"


class COPOCorrelation(dict):
    pass


class CourseOutcome(Document):
    subject_id: str
    department_id: str
    institution_id: str

    co_code: str
    co_number: int
    description: str
    bloom_level: Optional[BloomLevel] = None

    po_mapping: list[dict] = Field(default_factory=list)
    pso_mapping: list[dict] = Field(default_factory=list)

    is_active: bool = True
    is_deleted: bool = False

    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    class Settings:
        name = "course_outcomes"
        indexes = [
            IndexModel([("subject_id", ASCENDING)]),
            IndexModel([("department_id", ASCENDING)]),
        ]
