from datetime import datetime

from beanie import Document
from pydantic import Field
from pymongo import IndexModel, ASCENDING


class COPOMapping(Document):
    subject_id: str
    program_id: str
    institution_id: str
    academic_year: str

    mapping_matrix: list[dict] = Field(default_factory=list)

    created_by: str
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    class Settings:
        name = "co_po_mappings"
        indexes = [
            IndexModel(
                [("subject_id", ASCENDING), ("academic_year", ASCENDING)],
                unique=True,
            ),
        ]
