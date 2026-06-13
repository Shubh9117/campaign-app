from datetime import datetime

from beanie import Document
from pydantic import Field
from pymongo import IndexModel, ASCENDING


class ProgramSpecificOutcome(Document):
    program_id: str
    institution_id: str

    pso_code: str
    pso_number: int
    title: str
    description: str

    target_attainment: float = 60.0

    is_active: bool = True
    is_deleted: bool = False

    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    class Settings:
        name = "program_specific_outcomes"
        indexes = [
            IndexModel([("program_id", ASCENDING), ("pso_number", ASCENDING)]),
        ]
