from datetime import datetime
from enum import Enum
from typing import Optional

from beanie import Document
from pydantic import Field
from pymongo import IndexModel, ASCENDING


class ProgramLevel(str, Enum):
    UG = "UG"
    PG = "PG"
    PHD = "PhD"
    DIPLOMA = "Diploma"


class Program(Document):
    department_id: str
    institution_id: str

    name: str
    short_name: str
    code: str
    level: ProgramLevel = ProgramLevel.UG
    duration_years: int = 4

    program_vision: Optional[str] = None
    program_mission: list[str] = Field(default_factory=list)

    po_ids: list[str] = Field(default_factory=list)
    pso_ids: list[str] = Field(default_factory=list)

    nba_category: Optional[str] = None
    accreditation_year: Optional[int] = None

    is_active: bool = True
    is_deleted: bool = False

    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    class Settings:
        name = "programs"
        indexes = [
            IndexModel([("department_id", ASCENDING)]),
            IndexModel([("institution_id", ASCENDING), ("code", ASCENDING)], unique=True),
        ]
