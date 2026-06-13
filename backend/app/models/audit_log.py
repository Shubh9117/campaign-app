from datetime import datetime
from typing import Optional

from beanie import Document
from pydantic import Field
from pymongo import IndexModel, ASCENDING, DESCENDING


class AuditLog(Document):
    institution_id: str
    user_id: str
    user_email: str
    user_role: str

    action: str
    resource_type: str
    resource_id: Optional[str] = None

    changes: Optional[dict] = None
    metadata: dict = Field(default_factory=dict)

    ip_address: Optional[str] = None
    user_agent: Optional[str] = None

    created_at: datetime = Field(default_factory=datetime.utcnow)

    class Settings:
        name = "audit_logs"
        indexes = [
            IndexModel([("institution_id", ASCENDING), ("created_at", DESCENDING)]),
            IndexModel([("user_id", ASCENDING), ("created_at", DESCENDING)]),
            IndexModel([("resource_type", ASCENDING), ("resource_id", ASCENDING)]),
        ]
