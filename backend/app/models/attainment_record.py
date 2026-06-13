from datetime import datetime
from enum import Enum
from typing import Optional

from beanie import Document
from pydantic import Field
from pymongo import IndexModel, ASCENDING


class AttainmentType(str, Enum):
    CO = "co"
    PO = "po"
    PSO = "pso"


class AttainmentRecord(Document):
    institution_id: str
    department_id: str
    program_id: str

    academic_year: str
    semester: Optional[int] = None

    attainment_type: AttainmentType

    subject_id: Optional[str] = None

    co_attainments: list[dict] = Field(default_factory=list)
    po_attainments: list[dict] = Field(default_factory=list)
    pso_attainments: list[dict] = Field(default_factory=list)

    calculated_at: datetime = Field(default_factory=datetime.utcnow)
    calculated_by: str = "auto"
    version: int = 1

    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    class Settings:
        name = "attainment_records"
        indexes = [
            IndexModel([("program_id", ASCENDING), ("academic_year", ASCENDING), ("attainment_type", ASCENDING)]),
            IndexModel([("subject_id", ASCENDING), ("academic_year", ASCENDING), ("semester", ASCENDING)]),
        ]
