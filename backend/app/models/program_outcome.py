from datetime import datetime
from typing import Optional

from beanie import Document
from pydantic import Field
from pymongo import IndexModel, ASCENDING


class ProgramOutcome(Document):
    program_id: str
    institution_id: str

    po_code: str
    po_number: int
    title: str
    description: str

    is_nba_standard: bool = True
    target_attainment: float = 60.0

    is_active: bool = True
    is_deleted: bool = False

    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    class Settings:
        name = "program_outcomes"
        indexes = [
            IndexModel([("program_id", ASCENDING), ("po_number", ASCENDING)]),
        ]
