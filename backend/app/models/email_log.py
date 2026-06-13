from datetime import datetime
from enum import Enum
from typing import Optional

from beanie import Document
from pydantic import Field
from pymongo import IndexModel, ASCENDING


class EmailStatus(str, Enum):
    QUEUED = "queued"
    SENT = "sent"
    DELIVERED = "delivered"
    OPENED = "opened"
    BOUNCED = "bounced"
    FAILED = "failed"


class EmailLog(Document):
    email_campaign_id: str
    feedback_token_id: str
    institution_id: str

    recipient_email: str
    recipient_name: str

    status: EmailStatus = EmailStatus.QUEUED
    sent_at: Optional[datetime] = None
    opened_at: Optional[datetime] = None
    error_message: Optional[str] = None

    created_at: datetime = Field(default_factory=datetime.utcnow)

    class Settings:
        name = "email_logs"
        indexes = [
            IndexModel([("email_campaign_id", ASCENDING)]),
            IndexModel([("feedback_token_id", ASCENDING)]),
        ]
