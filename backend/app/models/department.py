from datetime import datetime
from typing import Optional

from beanie import Document
from pydantic import Field
from pymongo import IndexModel, ASCENDING


class AccreditationInfo(dict):
    pass


class Department(Document):
    institution_id: str
    name: str
    code: str
    short_name: Optional[str] = None
    hod_id: Optional[str] = None
    program_ids: list[str] = Field(default_factory=list)

    accreditation: dict = Field(default_factory=lambda: {
        "nba_status": None,
        "naac_grade": None,
        "last_accreditation_year": None,
        "next_renewal_year": None,
    })

    contact_email: Optional[str] = None
    is_active: bool = True
    is_deleted: bool = False

    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    class Settings:
        name = "departments"
        indexes = [
            IndexModel([("institution_id", ASCENDING), ("code", ASCENDING)], unique=True),
        ]
