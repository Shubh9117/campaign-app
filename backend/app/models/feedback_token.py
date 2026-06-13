from datetime import datetime
from enum import Enum
from typing import Optional

from beanie import Document, Indexed
from pydantic import Field
from pymongo import IndexModel, ASCENDING, DESCENDING


class TokenStatus(str, Enum):
    PENDING = "pending"
    SENT = "sent"
    OPENED = "opened"
    SUBMITTED = "submitted"
    EXPIRED = "expired"
    BOUNCED = "bounced"


class FeedbackToken(Document):
    campaign_id: str
    institution_id: str

    token: Indexed(str, unique=True)

    respondent_id: Optional[str] = None
    respondent_type: str
    respondent_name: str
    respondent_email: str

    status: TokenStatus = TokenStatus.PENDING

    email_sent_at: Optional[datetime] = None
    email_opened_at: Optional[datetime] = None
    form_first_opened_at: Optional[datetime] = None
    submitted_at: Optional[datetime] = None
    submission_ip: Optional[str] = None
    user_agent: Optional[str] = None

    expires_at: datetime

    reminders_sent: list[dict] = Field(default_factory=list)

    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    class Settings:
        name = "feedback_tokens"
        indexes = [
            IndexModel([("campaign_id", ASCENDING), ("status", ASCENDING)]),
            IndexModel([("campaign_id", ASCENDING), ("respondent_email", ASCENDING)]),
            IndexModel([("expires_at", ASCENDING)]),
        ]
